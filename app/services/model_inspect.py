"""Inspector artefak model lokal (MIG-02): folder/file di disk → field katalog `models`.

Tanpa import openvino (dipakai gateway, CLI dan konsol). Engine tetap OpenVINO di GPU/NPU:
- IR OpenVINO → siap didaftarkan;
- GGUF → `LLMPipeline` OpenVINO GenAI (eksperimental);
- safetensors Hugging Face → perlu konversi `optimum-cli export openvino`;
- format lain → ditolak dengan alasan."""

import json
import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from app.schemas.catalog import derive_tasks
from app.utils.errors import InvalidRequestError
from app.utils.gguf import GGUFError, read_metadata

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CACHE_DIR = "local_models/ov_cache"
DEFAULT_MAX_INPUT_TOKENS = 2048
DEFAULT_MAX_OUTPUT_TOKENS = 4096

# jenis artefak → (runtime_backend, model_type, task optimum-cli untuk konversi)
KINDS: dict[str, tuple[str, str, str]] = {
    "llm": ("openvino_llm", "chat", "text-generation-with-past"),
    "vlm": ("openvino_vlm", "chat", "image-text-to-text"),
    "embed": ("openvino_embed", "embedding", "feature-extraction"),
    "rerank": ("openvino_rerank", "rerank", "text-classification"),
    "diffusion": ("openvino_diffusion", "image", "text-to-image"),
}
PIPELINE_TAGS = {
    "text-generation": "llm",
    "image-text-to-text": "vlm",
    "feature-extraction": "embed",
    "sentence-similarity": "embed",
    "text-ranking": "rerank",
    "text-classification": "rerank",
    "text-to-image": "diffusion",
}
QWEN_FIM = {
    "fim_template": "<|fim_prefix|>{prefix}<|fim_suffix|>{suffix}<|fim_middle|>",
    "fim_stop": ["<|endoftext|>", "<|fim_pad|>", "<|file_sep|>"],
}
# Prompt yes/no Qwen3-Reranker (model card). TextRerankPipeline mengirim query + dokumen mentah
# tanpa chat template, jadi backend merakit prompt; dipotong di "<Document>:" | " {document}"
# agar tokenisasi sama dengan prompt utuh. Diverifikasi scripts/spike_rerank.py.
QWEN3_RERANK = {
    "query_template": (
        "<|im_start|>system\nJudge whether the Document meets the requirements based on the "
        'Query and the Instruct provided. Note that the answer can only be "yes" or "no".'
        "<|im_end|>\n<|im_start|>user\n<Instruct>: Given a web search query, retrieve relevant "
        "passages that answer the query\n<Query>: {query}\n<Document>:"
    ),
    "document_template": " {document}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n",
}
GGUF_WARNING = (
    "GGUF dibaca OpenVINO GenAI secara eksperimental (arsitektur & kuantisasi terbatas, mis. "
    "Llama/Qwen2/Qwen3 Q4_0/Q4_K_M/Q8_0/F16); uji dengan smoke_local sebelum dipakai"
)
_HF_REPO_DIR = re.compile(r"^models--(?P<org>[^-].*?)--(?P<name>.+)$")
_REPO_ID = re.compile(r"^[\w.-]+/[\w.-]+$")


@dataclass(frozen=True, slots=True)
class ArtifactInfo:
    path: str
    format: str  # openvino_ir | gguf | hf_safetensors | unknown
    name: str
    runtime_backend: str | None = None
    model_type: str | None = None
    supports_tools: bool = False
    supports_vision: bool = False
    supports_json_mode: bool = False
    supports_fim: bool = False
    supports_streaming: bool = True
    tool_format: str | None = None  # hermes | xml_function | unknown
    context_window: int | None = None
    max_output_tokens: int | None = None
    embedding_dimensions: int | None = None
    license: str | None = None
    source_repo: str | None = None
    needs_conversion: bool = False
    convert_task: str | None = None
    config: dict[str, Any] = field(default_factory=dict)
    warnings: tuple[str, ...] = ()

    @property
    def tasks(self) -> tuple[str, ...]:
        if self.model_type is None:
            return ()
        return derive_tasks(
            self.model_type,
            tools=self.supports_tools,
            vision=self.supports_vision,
            json_mode=self.supports_json_mode,
            fim=self.supports_fim,
            config=self.config,
        )

    @property
    def suggested_alias(self) -> str:
        return f"local/{slug(self.name)}"

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "tasks": list(self.tasks), "suggested_alias": self.suggested_alias}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9._-]+", "-", name.lower()).strip("-.") or "model"


# ------------------------------------------------------------------ resolve
def _snapshot(repo_dir: Path) -> Path:
    """Folder `models--Org--Name` cache HF → snapshot aktif (refs/main, atau yang terbaru)."""
    ref = repo_dir / "refs" / "main"
    if ref.is_file():
        snap = repo_dir / "snapshots" / ref.read_text(encoding="utf-8").strip()
        if snap.is_dir():
            return snap
    snaps = sorted((repo_dir / "snapshots").glob("*"), key=lambda p: p.stat().st_mtime)
    if not snaps:
        raise InvalidRequestError(f"cache HF {repo_dir.name} tidak punya snapshot", param="path")
    return snaps[-1]


def _from_repo_id(repo_id: str, roots: Sequence[Path]) -> Path | None:
    folder = "models--" + repo_id.replace("/", "--")
    for root in roots:
        for candidate in (root / folder, root / "hub" / folder):
            if candidate.is_dir():
                return _snapshot(candidate)
    return None


def _inside(path: Path, roots: Sequence[Path]) -> bool:
    return any(path.is_relative_to(root.resolve()) for root in roots)


def resolve_source(source: str, roots: Sequence[Path]) -> Path:
    """Path (absolut/relatif root proyek), folder cache HF, atau id repo `org/nama` → path
    artefak. Hanya boleh di dalam `roots` (folder model yang diizinkan; anti path traversal)."""
    raw = source.strip()
    if not raw:
        raise InvalidRequestError("path model wajib diisi", param="path")
    candidate = Path(raw)
    path = candidate if candidate.is_absolute() else ROOT / candidate
    if not path.exists() and _REPO_ID.fullmatch(raw):
        found = _from_repo_id(raw, roots)
        if found is None:
            raise InvalidRequestError(
                f"repo '{raw}' tidak ada di cache Hugging Face lokal", param="path"
            )
        path = found
    path = path.resolve()
    if not _inside(path, roots):
        raise InvalidRequestError(
            "path di luar folder model yang diizinkan (local_models / cache Hugging Face)",
            param="path",
        )
    if not path.exists():
        raise InvalidRequestError(f"path tidak ada: {raw}", param="path")
    if path.is_dir() and _HF_REPO_DIR.match(path.name):
        path = _snapshot(path)
    return path


# ------------------------------------------------------------------ sinyal
def _json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _front_matter(path: Path) -> dict[str, str]:
    """Front matter README model card: hanya `key: nilai` sebaris + item list pertama."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    out: dict[str, str] = {}
    key = None
    for line in (match.group(1) if match else "").splitlines():
        if m := re.match(r"^([A-Za-z_]+):\s*(.*)$", line):
            key, value = m.group(1), m.group(2).strip().strip("'\"")
            if value:
                out[key] = value
        elif key and key not in out and (m := re.match(r"^\s*-\s*(.+)$", line)):
            out[key] = m.group(1).strip().strip("'\"")
    return out


def _chat_template(folder: Path) -> str:
    jinja = folder / "chat_template.jinja"
    if jinja.is_file():
        return jinja.read_text(encoding="utf-8", errors="replace")
    for name in ("chat_template.json", "tokenizer_config.json"):
        value = _json(folder / name).get("chat_template")
        if isinstance(value, list):  # beberapa template bernama
            value = " ".join(str(v.get("template", "")) for v in value if isinstance(v, dict))
        if isinstance(value, str) and value:
            return value
    return ""


def _repo_of(path: Path) -> tuple[str, str | None]:
    """(nama tampilan, id repo HF bila path ada di cache HF)."""
    for part in reversed(path.parts):
        if m := _HF_REPO_DIR.match(part):
            return m.group("name"), f"{m.group('org')}/{m.group('name')}"
    return (path.stem if path.is_file() else path.name), None


@dataclass(slots=True)
class _Signals:
    folder: Path
    names: frozenset[str]
    cfg: dict[str, Any]
    card: dict[str, str]
    template: str
    hints: str

    @property
    def arch(self) -> str:
        archs = self.cfg.get("architectures") or [""]
        return str(archs[0])

    def text_cfg(self, key: str) -> Any:
        return self.cfg.get(key) or (self.cfg.get("text_config") or {}).get(key)


def _signals(folder: Path, name: str) -> _Signals:
    names = frozenset(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file())
    cfg = _json(folder / "config.json")
    card = _front_matter(folder / "README.md")
    tokenizer_src = (_json(folder / "openvino_config.json").get("quantization_config") or {}).get(
        "tokenizer"
    )
    hint_parts = [name, str(cfg.get("_name_or_path") or ""), card.get("base_model", "")]
    if tokenizer_src:
        hint_parts.append(re.split(r"[\\/]", str(tokenizer_src))[-1])
    return _Signals(folder, names, cfg, card, _chat_template(folder), " ".join(hint_parts).lower())


def _kind(s: _Signals) -> str:
    if "model_index.json" in s.names:
        return "diffusion"
    if "openvino_language_model.xml" in s.names or "vision_config" in s.cfg:
        return "vlm"
    tagged = PIPELINE_TAGS.get(s.card.get("pipeline_tag", ""))
    if tagged:
        return tagged
    if "modules.json" in s.names:
        # sentence-transformers: CrossEncoder (mis. repo resmi Qwen3-Reranker) = reranker
        st_cfg = _json(s.folder / "config_sentence_transformers.json")
        return "rerank" if st_cfg.get("model_type") == "CrossEncoder" else "embed"
    if "rerank" in s.hints:
        return "rerank"
    if "embed" in s.hints:
        return "embed"
    if s.arch.endswith("ForSequenceClassification"):
        return "rerank"
    if s.arch.endswith("Model") and not s.arch.endswith(("ForCausalLM", "Generation")):
        return "embed"
    return "llm"


def tool_format(template: str) -> str | None:
    if "tools" not in template:
        return None
    if "<function=" in template:
        return "xml_function"
    if "<tool_call>" in template:
        return "hermes"
    return "unknown"


def _pooling(s: _Signals) -> str:
    pooling = _json(s.folder / "1_Pooling" / "config.json")
    if pooling.get("pooling_mode_lasttoken"):
        return "last_token"
    if pooling.get("pooling_mode_cls_token"):
        return "cls"
    if pooling.get("pooling_mode_mean_tokens"):
        return "mean"
    return "last_token" if s.arch.endswith("ForCausalLM") else "mean"


# ------------------------------------------------------------------ inspect
def _format(s: _Signals) -> str:
    if any(n.rsplit("/", 1)[-1].startswith("openvino") and n.endswith(".xml") for n in s.names):
        return "openvino_ir"
    if any(
        n.endswith(".safetensors") or n.rsplit("/", 1)[-1].startswith("pytorch_model")
        for n in s.names
    ):
        return "hf_safetensors"
    return "unknown"


def _base_fields(kind: str, s: _Signals) -> dict[str, Any]:
    backend, model_type, task = KINDS[kind]
    if kind == "rerank" and not s.arch.endswith("ForSequenceClassification"):
        task = "text-generation"  # reranker berbasis decoder (mis. Qwen3-Reranker)
    context = s.text_cfg("max_position_embeddings")
    return {
        "runtime_backend": backend,
        "model_type": model_type,
        "convert_task": task,
        "context_window": int(context) if context else None,
        "license": s.card.get("license"),
        "supports_streaming": kind in ("llm", "vlm"),
    }


def _kind_fields(
    kind: str, s: _Signals, fields: dict[str, Any]
) -> tuple[dict[str, Any], list[str]]:
    config: dict[str, Any] = {"device": "GPU", "cache_dir": DEFAULT_CACHE_DIR}
    warnings: list[str] = []
    out: dict[str, Any] = {}
    context = fields["context_window"]
    if kind in ("llm", "vlm"):
        fmt = tool_format(s.template)
        out.update(tool_format=fmt, supports_tools=fmt == "hermes", supports_vision=kind == "vlm")
        out.update(supports_json_mode=kind == "llm", max_output_tokens=DEFAULT_MAX_OUTPUT_TOKENS)
        if fmt == "hermes":
            config["tool_parser"] = "hermes"
        elif fmt:
            warnings.append(
                f"format tool call '{fmt}' belum didukung parser runtime (hanya hermes): "
                "model didaftarkan TANPA tools (bukan agentic)"
            )
        if kind == "llm" and "coder" in s.hints and "<|fim_prefix|>" in _tokenizer_text(s.folder):
            out["supports_fim"] = True
            config.update(QWEN_FIM)
    elif kind in ("embed", "rerank"):
        config["max_input_tokens"] = min(
            int(context or DEFAULT_MAX_INPUT_TOKENS), DEFAULT_MAX_INPUT_TOKENS
        )
        if kind == "rerank" and s.arch.startswith("Qwen3"):  # CausalLM maupun varian seq-cls
            config.update(QWEN3_RERANK)
        if kind == "embed":
            config.update(pooling=_pooling(s), max_batch=8)
            hidden = s.text_cfg("hidden_size")
            out["embedding_dimensions"] = int(hidden) if hidden else None
    else:
        config["tasks"] = ["text-to-image", "image-to-image"]
    return {**out, "config": config}, warnings


def _tokenizer_text(folder: Path) -> str:
    path = folder / "tokenizer.json"
    try:
        return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
    except OSError:
        return ""


def _inspect_folder(folder: Path) -> ArtifactInfo:
    name, repo = _repo_of(folder)
    s = _signals(folder, name)
    fmt = _format(s)
    if fmt == "unknown":
        return _unknown(folder, name, repo)
    kind = _kind(s)
    fields = _base_fields(kind, s)
    extra, warnings = _kind_fields(kind, s, fields)
    needs_conversion = fmt == "hf_safetensors"
    if needs_conversion:
        warnings.append(
            f"perlu konversi ke IR OpenVINO (optimum-cli export openvino --task "
            f"{fields['convert_task']}); jalankan add-local --convert"
        )
    return ArtifactInfo(
        path=str(folder),
        format=fmt,
        name=name,
        source_repo=repo,
        needs_conversion=needs_conversion,
        warnings=tuple(warnings),
        **fields,
        **extra,
    )


def _inspect_gguf(path: Path) -> ArtifactInfo:
    name, repo = _repo_of(path)
    try:
        meta = read_metadata(path)
    except (GGUFError, OSError) as exc:
        return _unknown(path, name, repo, f"GGUF tidak terbaca: {exc}")
    arch = str(meta.get("general.architecture") or "")
    context = meta.get(f"{arch}.context_length")
    template = str(meta.get("tokenizer.chat_template") or "")
    fmt = tool_format(template)
    warnings = [GGUF_WARNING]
    if fmt and fmt != "hermes":
        warnings.append(f"format tool call '{fmt}' belum didukung parser runtime: tanpa tools")
    config = {"device": "GPU", "cache_dir": DEFAULT_CACHE_DIR}
    if fmt == "hermes":
        config["tool_parser"] = "hermes"
    return ArtifactInfo(
        path=str(path),
        format="gguf",
        name=name,
        source_repo=repo,
        runtime_backend="openvino_llm",
        model_type="chat",
        supports_tools=fmt == "hermes",
        supports_json_mode=True,
        tool_format=fmt,
        max_output_tokens=DEFAULT_MAX_OUTPUT_TOKENS,
        context_window=int(context) if context else None,
        license=meta.get("general.license"),
        config=config,
        warnings=tuple(warnings),
    )


def _unknown(path: Path, name: str, repo: str | None, reason: str | None = None) -> ArtifactInfo:
    return ArtifactInfo(
        path=str(path),
        format="unknown",
        name=name,
        source_repo=repo,
        warnings=(
            reason
            or "format tidak dikenali: hanya IR OpenVINO, GGUF, atau "
            "safetensors Hugging Face yang didukung",
        ),
    )


def inspect_artifact(path: Path) -> ArtifactInfo:
    path = Path(path)
    if path.is_file():
        if path.suffix.lower() == ".gguf":
            return _inspect_gguf(path)
        return _unknown(path, path.stem, None)
    ggufs = sorted(path.glob("*.gguf"))
    has_ir = any(path.rglob("openvino*.xml"))
    if len(ggufs) == 1 and not has_ir:
        return _inspect_gguf(ggufs[0])
    info = _inspect_folder(path)
    if len(ggufs) > 1 and info.format == "unknown":
        files = ", ".join(g.name for g in ggufs[:5])
        return _unknown(
            path, info.name, info.source_repo, f"beberapa file GGUF, pilih satu: {files}"
        )
    return info
