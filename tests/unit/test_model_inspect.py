"""Inspector artefak model lokal (MIG-02): format apa pun di disk → field katalog."""

import json
import struct
from pathlib import Path

import pytest

from app.services.model_inspect import inspect_artifact, resolve_source
from app.utils.errors import InvalidRequestError

HERMES_TEMPLATE = (
    '{%- if tools %}<tools>{{ tools }}</tools> return <tool_call>\\n{"name": <function-name>, '
    '"arguments": <args>}\\n</tool_call>{%- endif %}'
)
XML_FUNCTION_TEMPLATE = '{%- if tools %}{{ "<tool_call>\\n<function=" + name + ">" }}{%- endif %}'


def _write(folder: Path, files: dict[str, object]) -> Path:
    for name, content in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        elif isinstance(content, str):
            path.write_text(content, encoding="utf-8")
        else:
            path.write_text(json.dumps(content), encoding="utf-8")
    return folder


def _ov_llm(folder: Path, **extra: object) -> Path:
    files: dict[str, object] = {
        "openvino_model.xml": "<net/>",
        "openvino_model.bin": b"\0",
        "openvino_tokenizer.xml": "<net/>",
        "config.json": {
            "architectures": ["Qwen3ForCausalLM"],
            "max_position_embeddings": 32768,
            "hidden_size": 1024,
        },
        "tokenizer.json": {"added_tokens": [{"content": "<|fim_prefix|>"}]},
    }
    files.update(extra)
    return _write(folder, files)


def test_openvino_chat_model_with_hermes_tools(tmp_path):
    path = _ov_llm(
        tmp_path / "Qwen3-4B-Instruct-2507-int4", **{"chat_template.jinja": HERMES_TEMPLATE}
    )

    info = inspect_artifact(path)

    assert info.format == "openvino_ir"
    assert info.runtime_backend == "openvino_llm"
    assert info.model_type == "chat"
    assert info.supports_tools is True
    assert info.tool_format == "hermes"
    assert info.config["tool_parser"] == "hermes"
    assert info.supports_fim is False  # token FIM ada di semua Qwen; hanya model coder
    assert info.context_window == 32768
    assert info.suggested_alias == "local/qwen3-4b-instruct-2507-int4"
    assert info.needs_conversion is False
    assert set(info.tasks) >= {"chat", "tools"}


def test_unknown_tool_format_is_not_agentic(tmp_path):
    path = _ov_llm(tmp_path / "some-chat", **{"chat_template.jinja": XML_FUNCTION_TEMPLATE})

    info = inspect_artifact(path)

    assert info.supports_tools is False
    assert info.tool_format == "xml_function"
    assert any("tool" in w for w in info.warnings)
    assert "tools" not in info.tasks


def test_coder_model_gets_fim(tmp_path):
    path = _ov_llm(tmp_path / "qwen2.5-coder-1.5b-int4", **{"chat_template.jinja": HERMES_TEMPLATE})

    info = inspect_artifact(path)

    assert info.supports_fim is True
    assert "<|fim_prefix|>" in info.config["fim_template"]
    assert "completion" in info.tasks


def test_embedding_detected_from_name_and_pooling(tmp_path):
    path = _ov_llm(
        tmp_path / "qwen3-embedding-0.6b-int8", **{"chat_template.jinja": HERMES_TEMPLATE}
    )

    info = inspect_artifact(path)

    assert info.runtime_backend == "openvino_embed"
    assert info.model_type == "embedding"
    assert info.embedding_dimensions == 1024
    assert info.config["pooling"] == "last_token"  # model decoder → last-token
    assert info.supports_tools is False and info.supports_streaming is False
    assert info.tasks == ("embedding",)


def test_sentence_transformers_mean_pooling(tmp_path):
    path = _write(
        tmp_path / "multilingual-e5-small-ov",
        {
            "openvino_model.xml": "<net/>",
            "config.json": {
                "architectures": ["BertModel"],
                "hidden_size": 384,
                "max_position_embeddings": 512,
            },
            "modules.json": [{"path": "1_Pooling", "type": "sentence_transformers.models.Pooling"}],
            "1_Pooling/config.json": {"pooling_mode_mean_tokens": True},
        },
    )

    info = inspect_artifact(path)

    assert info.model_type == "embedding"
    assert info.config["pooling"] == "mean"
    assert info.embedding_dimensions == 384


def test_reranker_detected_from_readme_pipeline_tag(tmp_path):
    path = _ov_llm(
        tmp_path / "some-model",
        **{"README.md": "---\nlicense: apache-2.0\npipeline_tag: text-ranking\n---\n"},
    )

    info = inspect_artifact(path)

    assert info.runtime_backend == "openvino_rerank"
    assert info.model_type == "rerank"
    assert info.license == "apache-2.0"
    assert info.tasks == ("rerank",)


def test_vlm_detected_from_ir_files(tmp_path):
    path = _write(
        tmp_path / "LFM3-VL-2B-int4-ov",
        {
            "openvino_language_model.xml": "<net/>",
            "openvino_vision_embeddings_model.xml": "<net/>",
            "config.json": {
                "architectures": ["Lfm3VlForConditionalGeneration"],
                "text_config": {"max_position_embeddings": 128000},
            },
            "chat_template.jinja": HERMES_TEMPLATE,
        },
    )

    info = inspect_artifact(path)

    assert info.runtime_backend == "openvino_vlm"
    assert info.supports_vision is True
    assert info.context_window == 128000
    assert "vision" in info.tasks


def test_diffusion_folder(tmp_path):
    path = _write(
        tmp_path / "sd15-int8",
        {
            "model_index.json": {"_class_name": "StableDiffusionPipeline"},
            "unet/openvino_model.xml": "<net/>",
        },
    )

    info = inspect_artifact(path)

    assert info.runtime_backend == "openvino_diffusion"
    assert info.model_type == "image"
    assert info.tasks == ("text-to-image", "image-to-image")
    assert info.supports_streaming is False


def test_safetensors_needs_conversion(tmp_path):
    path = _write(
        tmp_path / "Qwen3-Reranker-0.6B",
        {"model.safetensors": b"\0", "config.json": {"architectures": ["Qwen3ForCausalLM"]}},
    )

    info = inspect_artifact(path)

    assert info.format == "hf_safetensors"
    assert info.needs_conversion is True
    assert info.model_type == "rerank"
    assert info.convert_task
    # Qwen3-Reranker: prompt yes/no dirakit backend (pipeline tidak memakai chat template)
    assert "{query}" in info.config["query_template"]
    assert info.config["query_template"].endswith("<Document>:")
    assert info.config["document_template"].startswith(" {document}<|im_end|>")


def test_sentence_transformers_cross_encoder_is_reranker_not_embedding(tmp_path):
    # repo resmi Qwen/Qwen3-Reranker-0.6B memuat modules.json (CrossEncoder sentence-transformers)
    path = _write(
        tmp_path / "some-ranker",
        {
            "model.safetensors": b"\0",
            "config.json": {"architectures": ["Qwen3ForCausalLM"]},
            "modules.json": [{"idx": 0, "path": "", "type": "x.Transformer"}],
            "config_sentence_transformers.json": {"model_type": "CrossEncoder"},
        },
    )

    info = inspect_artifact(path)

    assert info.model_type == "rerank"
    assert info.convert_task == "text-generation"
    assert "query_template" in info.config


def test_cross_encoder_reranker_has_no_prompt_template(tmp_path):
    path = _write(
        tmp_path / "bge-reranker-base",
        {
            "model.safetensors": b"\0",
            "config.json": {"architectures": ["XLMRobertaForSequenceClassification"]},
        },
    )

    info = inspect_artifact(path)

    assert info.model_type == "rerank"
    assert "query_template" not in info.config


def _gguf(path: Path, kv: dict[str, object]) -> Path:
    def s(text: str) -> bytes:
        raw = text.encode()
        return struct.pack("<Q", len(raw)) + raw

    body = b""
    for key, value in kv.items():
        if isinstance(value, str):
            body += s(key) + struct.pack("<I", 8) + s(value)
        elif isinstance(value, list):  # array string
            body += s(key) + struct.pack("<I", 9) + struct.pack("<IQ", 8, len(value))
            body += b"".join(s(v) for v in value)
        else:
            body += s(key) + struct.pack("<I", 4) + struct.pack("<I", value)
    path.write_bytes(b"GGUF" + struct.pack("<IQQ", 3, 0, len(kv)) + body)
    return path


def test_gguf_file_read_from_header(tmp_path):
    path = _gguf(
        tmp_path / "Llama-3.2-3B-Instruct-Q4_K_M.gguf",
        {
            "general.architecture": "llama",
            "tokenizer.ggml.tokens": ["a", "b", "c"],
            "llama.context_length": 131072,
            "tokenizer.chat_template": HERMES_TEMPLATE,
        },
    )

    info = inspect_artifact(path)

    assert info.format == "gguf"
    assert info.runtime_backend == "openvino_llm"
    assert info.context_window == 131072
    assert info.supports_tools is True
    assert any("GGUF" in w for w in info.warnings)


def test_folder_with_single_gguf_points_to_file(tmp_path):
    folder = tmp_path / "phi"
    folder.mkdir()
    _gguf(folder / "phi-4-mini-q4.gguf", {"general.architecture": "phi3"})

    info = inspect_artifact(folder)

    assert info.path.endswith("phi-4-mini-q4.gguf")


def test_unknown_format_rejected(tmp_path):
    path = _write(tmp_path / "onnx-only", {"model.onnx": b"\0"})

    info = inspect_artifact(path)

    assert info.format == "unknown"
    assert info.runtime_backend is None
    assert info.warnings


def test_resolve_hf_cache_repo_id(tmp_path):
    snap = tmp_path / "hub" / "models--Qwen--Qwen3-Reranker-0.6B" / "snapshots" / "abc123"
    _write(snap, {"config.json": {}, "model.safetensors": b"\0"})
    (snap.parents[1] / "refs").mkdir()
    (snap.parents[1] / "refs" / "main").write_text("abc123")

    assert resolve_source("Qwen/Qwen3-Reranker-0.6B", roots=[tmp_path]) == snap
    assert resolve_source(str(snap.parents[1]), roots=[tmp_path]) == snap


def test_resolve_rejects_path_outside_roots(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    with pytest.raises(InvalidRequestError):
        resolve_source(str(outside), roots=[tmp_path / "allowed"])


def test_hf_cache_name_hint(tmp_path):
    snap = tmp_path / "models--Qwen--Qwen3-Reranker-0.6B" / "snapshots" / "abc"
    _write(
        snap, {"model.safetensors": b"\0", "config.json": {"architectures": ["Qwen3ForCausalLM"]}}
    )

    info = inspect_artifact(snap)

    assert info.name == "Qwen3-Reranker-0.6B"
    assert info.source_repo == "Qwen/Qwen3-Reranker-0.6B"
