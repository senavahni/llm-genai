"""MIG-02: preset provider + parsing daftar model (tanpa jaringan)."""

import argparse
import re
import uuid
from types import SimpleNamespace

import httpx2
import pytest

from app.core.config import get_settings
from app.schemas.catalog import ProviderConfig
from app.services.provider_discovery_service import alias_for
from app.services.providers.discovery import guess_model_type, parse_openai_model
from app.services.providers.gemini_provider import gemini_discovered
from app.services.providers.openai_provider import OpenAIProvider
from app.services.providers.presets import PRESETS, get_preset
from app.utils.errors import NotFound, UpstreamError
from scripts.manage_models import preset_body

KEY_ENV = re.compile(r"^[A-Z][A-Z0-9_]*_API_KEY$")


@pytest.mark.parametrize(
    ("model_id", "expected"),
    [
        ("deepseek-chat", "chat"),
        ("text-embedding-3-small", "embedding"),
        ("jina-reranker-v2-base-multilingual", "rerank"),
        ("whisper-large-v3", None),
        ("llama-guard-4-12b", None),
        ("black-forest-labs/FLUX.1-schnell", "image"),
    ],
)
def test_guess_model_type(model_id, expected):
    assert guess_model_type(model_id) == expected


def test_parse_plain_openai_model_has_no_reported_capabilities():
    model = parse_openai_model({"id": "deepseek-chat", "object": "model", "owned_by": "x"})
    assert model is not None
    assert model.model_type == "chat"
    assert model.reported_capabilities is False
    assert (model.supports_tools, model.input_cost_per_mtok) == (False, None)


def test_parse_openrouter_rich_fields():
    model = parse_openai_model(
        {
            "id": "qwen/qwen3-vl-32b",
            "name": "Qwen3 VL 32B",
            "context_length": 131072,
            "architecture": {"input_modalities": ["text", "image"]},
            "pricing": {"prompt": "0.0000002", "completion": "0.0000006"},
            "supported_parameters": ["tools", "response_format", "temperature"],
            "top_provider": {"max_completion_tokens": 32768},
        }
    )
    assert model is not None
    assert model.reported_capabilities is True
    assert (model.supports_tools, model.supports_vision, model.supports_json_mode) == (
        True,
        True,
        True,
    )
    assert model.context_window == 131072 and model.max_output_tokens == 32768
    assert model.input_cost_per_mtok == pytest.approx(0.2)
    assert model.output_cost_per_mtok == pytest.approx(0.6)


def test_parse_rejects_item_without_id_and_bad_price():
    assert parse_openai_model({"object": "model"}) is None
    model = parse_openai_model({"id": "m", "pricing": {"prompt": "-1", "completion": "n/a"}})
    assert model is not None
    assert (model.input_cost_per_mtok, model.output_cost_per_mtok) == (None, None)


def test_gemini_discovered_maps_supported_actions():
    chat = gemini_discovered(
        SimpleNamespace(
            name="models/gemini-2.5-flash",
            display_name="Gemini 2.5 Flash",
            supported_actions=["generateContent", "countTokens"],
            input_token_limit=1048576,
            output_token_limit=65536,
        )
    )
    embed = gemini_discovered(
        SimpleNamespace(name="models/gemini-embedding-001", supported_actions=["embedContent"])
    )
    other = gemini_discovered(SimpleNamespace(name="models/aqa", supported_actions=["x"]))
    assert chat is not None and chat.id == "gemini-2.5-flash"
    assert (chat.model_type, chat.supports_tools, chat.max_output_tokens) == ("chat", True, 65536)
    assert embed is not None and embed.model_type == "embedding" and not embed.supports_tools
    assert other is None


def _openai(handler) -> OpenAIProvider:
    cfg = ProviderConfig(
        id=uuid.uuid4(),
        code="groq",
        kind="remote",
        display_name="Groq",
        base_url="https://api.groq.com/openai/v1/",
        api_key_env="GROQ_API_KEY",
    )
    http = httpx2.AsyncClient(transport=httpx2.MockTransport(handler))
    return OpenAIProvider(cfg, http, get_settings())


async def test_openai_list_models_via_get_models(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk-test")
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["auth"] = request.headers.get("authorization")
        return httpx2.Response(
            200, json={"data": [{"id": "llama-3.3-70b"}, {"id": "whisper-large-v3"}, {"x": 1}]}
        )

    models = await _openai(handler).list_models()

    assert seen == {"url": "https://api.groq.com/openai/v1/models", "auth": "Bearer gsk-test"}
    assert [(m.id, m.model_type) for m in models] == [
        ("llama-3.3-70b", "chat"),
        ("whisper-large-v3", None),
    ]


async def test_openai_list_models_maps_auth_error(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk-test")
    provider = _openai(lambda r: httpx2.Response(401, json={"error": {"message": "bad key"}}))
    with pytest.raises(UpstreamError):
        await provider.list_models()


def test_presets_are_unique_and_hold_only_env_names():
    codes = [p.code for p in PRESETS]
    assert len(codes) == len(set(codes))
    for preset in PRESETS:
        assert preset.adapter in ("openai", "anthropic", "gemini")
        assert preset.api_key_env is None or KEY_ENV.match(preset.api_key_env)
        assert preset.requires_base_url or (preset.base_url or "").startswith("https://")
        assert preset.api_key_env or preset.config.get("auth") == "none" or preset.requires_base_url


def test_get_preset_unknown_lists_choices():
    assert get_preset("deepseek").base_url == "https://api.deepseek.com/v1"
    with pytest.raises(NotFound, match="deepseek"):
        get_preset("nope")


def test_alias_for_normalizes_upstream_id():
    assert alias_for("deepseek", "DeepSeek-Chat") == "deepseek/deepseek-chat"
    assert alias_for("openrouter", "qwen/qwen3:free") == "openrouter/qwen/qwen3-free"
    assert len(alias_for("x", "a" * 300)) == 128


def _args(**kw):
    base = {"code": None, "display_name": None, "base_url": None, "api_key_env": None}
    return argparse.Namespace(**{**base, "disabled": False, **kw})


def test_preset_body_fills_from_preset_and_overrides():
    body = preset_body(_args(preset="groq"))
    assert (body.code, body.adapter, body.api_key_env) == ("groq", "openai", "GROQ_API_KEY")
    custom = preset_body(_args(preset="vllm", code="lan-vllm", base_url="http://10.0.0.5:8000/v1"))
    assert custom.config == {"auth": "none"} and custom.base_url.startswith("http://10.")
    with pytest.raises(SystemExit, match="base-url"):
        preset_body(_args(preset="vllm"))
