"""MIG-02: opsi adapter per model (`models.config`) divalidasi + `tasks` diekspos seragam."""

import uuid
from pathlib import Path

import pytest
import yaml

from app.schemas.adapter_options import validate_model_options
from app.schemas.catalog import ModelConfig, RouteConfig
from app.schemas.converters import model_object, route_object
from app.utils.errors import Unprocessable

ROOT = Path(__file__).resolve().parents[2]


def test_all_seed_model_configs_are_valid():
    data = yaml.safe_load((ROOT / "scripts" / "seed_models.yaml").read_text(encoding="utf-8"))
    for model in data["models"]:
        validate_model_options(model.get("config") or {})


@pytest.mark.parametrize(
    "config",
    [
        {"max_tokens_param": "max_completion_tokens", "drop_params": ["temperature"]},
        {"extra_body": {"enable_thinking": False, "provider": {"order": ["groq"]}}},
        {"device": "GPU", "max_batch": 16, "tool_parser": "hermes"},  # kunci runtime: diizinkan
    ],
)
def test_valid_options_pass(config):
    validate_model_options(config)


@pytest.mark.parametrize(
    ("config", "param"),
    [
        ({"max_tokens_param": "max_length"}, "config.max_tokens_param"),
        ({"drop_params": "temperature"}, "config.drop_params"),
        ({"extra_body": ["x"]}, "config.extra_body"),
        ({"extra_body": {"model": "lain"}}, "config.extra_body"),
        ({"cached_input_cost_per_mtok": -1}, "config.cached_input_cost_per_mtok"),
        ({"tasks": ["text-to-video"]}, "config.tasks.0"),
    ],
)
def test_invalid_options_rejected_with_param(config, param):
    with pytest.raises(Unprocessable) as info:
        validate_model_options(config)
    assert info.value.param == param


def _model(alias: str, model_type: str, **kw) -> ModelConfig:
    return ModelConfig(
        id=uuid.uuid4(),
        alias=alias,
        provider_code="p",
        upstream_name=alias,
        model_type=model_type,
        **kw,
    )


def test_model_and_route_objects_expose_tasks():
    agent = _model("a", "chat", supports_tools=True, supports_json_mode=True)
    reranker = _model("r", "rerank")
    route = RouteConfig(alias="mix")

    assert model_object(agent)["x_tasks"] == ["chat", "tools", "json"]
    assert model_object(reranker)["x_tasks"] == ["rerank"]
    assert model_object(reranker)["x_capabilities"]["rerank"] is True
    assert route_object(route, [agent, reranker])["x_tasks"] == ["chat", "json", "rerank", "tools"]
