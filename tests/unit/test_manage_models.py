"""CLI add-local (MIG-02): perintah konversi generik & body registrasi."""

import argparse
from pathlib import Path

from app.services.model_inspect import ArtifactInfo
from scripts.manage_models import (
    _register_body,
    build_convert_target,
    convert_command,
    default_weight_format,
)


def _info(**kw):
    base = {
        "path": "C:/hf/Qwen3-Reranker-0.6B",
        "format": "hf_safetensors",
        "name": "Qwen3-Reranker-0.6B",
        "model_type": "rerank",
        "runtime_backend": "openvino_rerank",
        "convert_task": "text-generation",
        "needs_conversion": True,
    }
    return ArtifactInfo(**{**base, **kw})


def test_convert_command_is_generic_and_safe():
    cmd = convert_command(_info(), Path("out/dir"), "int8")

    assert cmd[-9:] == [
        "export",
        "openvino",
        "--model",
        "C:/hf/Qwen3-Reranker-0.6B",
        "--task",
        "text-generation",
        "--weight-format",
        "int8",
        str(Path("out/dir")),
    ]
    assert "--trust-remote-code" not in cmd


def test_default_weight_format_by_type():
    assert default_weight_format(_info(model_type="chat")) == "int4"
    assert default_weight_format(_info(model_type="embedding")) == "int8"


def test_convert_target_named_after_source(tmp_path):
    assert build_convert_target(_info(), "int8", tmp_path) == tmp_path / "qwen3-reranker-0.6b-int8"


def test_register_body_from_cli_flags():
    args = argparse.Namespace(
        alias="local/x",
        device="npu",
        tier=None,
        enable=True,
        pin=False,
        no_tools=True,
        config='{"max_prompt_len": 2048}',
    )

    body = _register_body(args, "local_models/openvino/x")

    assert body.device == "npu" and body.is_enabled and body.supports_tools is False
    assert body.config == {"max_prompt_len": 2048}
