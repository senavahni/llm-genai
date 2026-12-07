"""MIG-02: `/v1/rerank` runtime + adapter gateway (lokal & remote OpenAI-compatible).
Tanpa DB/hardware: backend rerank nyata di atas `openvino_genai` palsu."""

import uuid

import httpx2
import pytest

from app.core.config import Settings, get_settings
from app.schemas.catalog import ModelConfig, ProviderConfig
from app.services.providers.local_runtime_provider import LocalRuntimeProvider
from app.services.providers.openai_provider import OpenAIProvider
from app.utils import errors as e
from runtime.backends import ov_common, ov_rerank_backend
from runtime.backends.ov_rerank_backend import OVRerankBackend
from runtime.core.catalog import LocalModelSpec, RuntimeCatalog
from runtime.core.lifespan import build_state
from runtime.device.probe import DeviceInfo, DeviceProbe
from runtime.main import create_runtime_app
from tests.fakes import fake_genai
from tests.fakes.fake_backend import FakeBackend, spec

TOKEN = {"X-Runtime-Token": get_settings().runtime_token.get_secret_value()}
DOCS = ["kucing tidur", "harga saham", "kucing makan ikan"]
RERANK_MODEL = ModelConfig(
    id=uuid.uuid4(),
    alias="local/qwen3-reranker-0.6b",
    provider_code="openvino",
    upstream_name="qwen3-reranker-0.6b",
    model_type="rerank",
    device="gpu",
    runtime_backend="openvino_rerank",
)


class _Events:
    def record(self, event: str, **kw) -> None:
        pass

    async def drain(self) -> None:
        pass


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setattr(ov_rerank_backend, "genai", fake_genai.module)
    ov_common._verified.clear()
    model = tmp_path / "qwen3-reranker"
    model.mkdir()
    (model / "openvino_model.xml").write_text("ir")
    rerank = LocalModelSpec(
        alias=RERANK_MODEL.alias,
        upstream_name=RERANK_MODEL.upstream_name,
        device="gpu",
        runtime_backend="openvino_rerank",
        model_type="rerank",
        artifact_path=str(model),
        vram_mb=800,
        config={"device": "GPU", "max_input_tokens": 8, "cache_dir": str(tmp_path / "cache")},
    )
    catalog = RuntimeCatalog(session_factory=None)  # type: ignore[arg-type]
    catalog.set({"qwen3-reranker-0.6b": rerank, "qwen2.5-7b": spec("local/qwen2.5-7b", 100)})
    settings: Settings = get_settings().model_copy(
        update={"runtime_queue_timeout_s": 5, "runtime_autoload": True}
    )
    runtime = create_runtime_app(settings, with_lifespan=False)
    probe = DeviceProbe(gpu=DeviceInfo(available=True), npu=DeviceInfo(available=True))

    def factory(s: LocalModelSpec):
        return OVRerankBackend(s) if s.runtime_backend == "openvino_rerank" else FakeBackend(s)

    runtime.state.rt = build_state(settings, probe, catalog, _Events(), backend_factory=factory)  # type: ignore[arg-type]
    yield runtime
    for m in runtime.state.rt.managers.values():
        m.close()


def _provider(cls, http, base_url, **cfg_kw):
    cfg = ProviderConfig(
        id=uuid.uuid4(),
        code="p",
        kind=cfg_kw.pop("kind", "local"),
        display_name="p",
        base_url=base_url,
        api_key_env=cfg_kw.pop("api_key_env", "RUNTIME_TOKEN"),
        **cfg_kw,
    )
    return cls(cfg, http, get_settings())


async def test_runtime_rerank_endpoint(app):
    async with httpx2.AsyncClient(
        transport=httpx2.ASGITransport(app=app), base_url="http://rt"
    ) as c:
        body = {"model": "qwen3-reranker-0.6b", "query": "kucing", "documents": DOCS}
        assert (await c.post("/v1/rerank", json=body)).status_code == 401
        r = await c.post("/v1/rerank", json=body, headers=TOKEN)
        chat = await c.post("/v1/rerank", json={**body, "model": "qwen2.5-7b"}, headers=TOKEN)
    assert r.status_code == 200, r.text
    data = r.json()
    assert {x["index"] for x in data["results"][:2]} == {0, 2}
    assert data["x_runtime"]["backend"] == "openvino_rerank"
    assert chat.status_code == 400 and chat.json()["error"]["code"] == "capability_not_supported"


async def test_gateway_local_provider_rerank(app):
    http = httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app))
    provider = _provider(LocalRuntimeProvider, http, "http://rt/v1")

    resp = await provider.rerank(RERANK_MODEL, "kucing", DOCS, 2, {})

    assert [r.index for r in resp.results] in ([0, 2], [2, 0])
    assert resp.usage.prompt_tokens > 0
    assert resp.runtime_meta is not None and resp.runtime_meta.device == "gpu"


async def test_gateway_local_provider_maps_runtime_errors(app):
    http = httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app))
    provider = _provider(LocalRuntimeProvider, http, "http://rt/v1")

    with pytest.raises(e.InputTooLong):
        await provider.rerank(RERANK_MODEL, "kucing", ["kata " * 20], None, {})
    resp = await provider.rerank(RERANK_MODEL, "kucing", ["kata " * 20], None, {"truncate": True})
    assert resp.runtime_meta.warnings == ["input_truncated:1"]


async def test_remote_openai_compatible_rerank(monkeypatch):
    """Provider custom (mis. Jina/vLLM) memakai adapter openai: POST {base}/rerank + Bearer."""
    monkeypatch.setenv("JINA_API_KEY", "jina-test")
    seen = {}

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen["url"], seen["auth"] = str(request.url), request.headers.get("authorization")
        seen["body"] = request.read()
        return httpx2.Response(
            200,
            json={
                "model": "jina-reranker-v2",
                "usage": {"total_tokens": 42},
                "results": [
                    {"index": 1, "relevance_score": 0.2},
                    {"index": 0, "relevance_score": 0.9},
                ],
            },
        )

    http = httpx2.AsyncClient(transport=httpx2.MockTransport(handler))
    provider = _provider(
        OpenAIProvider, http, "https://api.jina.ai/v1/", kind="remote", api_key_env="JINA_API_KEY"
    )
    model = ModelConfig(
        id=uuid.uuid4(),
        alias="jina/reranker",
        provider_code="p",
        upstream_name="jina-reranker-v2",
        model_type="rerank",
    )

    resp = await provider.rerank(model, "q", ["a", "b"], 2, {})

    assert seen["url"] == "https://api.jina.ai/v1/rerank"
    assert seen["auth"] == "Bearer jina-test"
    assert [r.index for r in resp.results] == [0, 1]
    assert resp.usage.prompt_tokens == 42


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (429, e.UpstreamRateLimited),
        (404, e.UpstreamError),
        (400, e.UpstreamBadRequest),
        (503, e.UpstreamError),
    ],
)
async def test_remote_rerank_http_errors(status, error, monkeypatch):
    monkeypatch.setenv("JINA_API_KEY", "jina-test")
    http = httpx2.AsyncClient(
        transport=httpx2.MockTransport(
            lambda r: httpx2.Response(status, json={"error": {"message": "x"}})
        )
    )
    provider = _provider(
        OpenAIProvider, http, "https://api.jina.ai/v1", kind="remote", api_key_env="JINA_API_KEY"
    )
    model = ModelConfig(
        id=uuid.uuid4(), alias="jina/r", provider_code="p", upstream_name="r", model_type="rerank"
    )
    with pytest.raises(error):
        await provider.rerank(model, "q", ["a"], None, {})
