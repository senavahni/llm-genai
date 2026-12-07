"""Preset provider (MIG-02): isian awal `POST /admin/providers` untuk API populer.

Adapter = format API (openai | anthropic | gemini). Nilai API key TIDAK pernah ada di sini:
`api_key_env` hanya NAMA variabel di `.env`. URL mengikuti dokumentasi resmi masing-masing
provider (Des 2026); cek ulang bila provider mengubah endpoint."""

from dataclasses import asdict, dataclass, field
from typing import Any

from app.utils.errors import NotFound


@dataclass(frozen=True, slots=True)
class ProviderPreset:
    code: str
    display_name: str
    adapter: str
    base_url: str | None
    api_key_env: str | None
    config: dict[str, Any] = field(default_factory=dict)
    requires_base_url: bool = False  # server LAN/self-hosted: alamat wajib diisi pemakai
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


_LAN = {"auth": "none"}

PRESETS: tuple[ProviderPreset, ...] = (
    ProviderPreset(
        "deepseek", "DeepSeek", "openai", "https://api.deepseek.com/v1", "DEEPSEEK_API_KEY"
    ),
    ProviderPreset("groq", "Groq", "openai", "https://api.groq.com/openai/v1", "GROQ_API_KEY"),
    ProviderPreset(
        "mistral", "Mistral AI", "openai", "https://api.mistral.ai/v1", "MISTRAL_API_KEY"
    ),
    ProviderPreset(
        "together", "Together AI", "openai", "https://api.together.xyz/v1", "TOGETHER_API_KEY"
    ),
    ProviderPreset(
        "fireworks",
        "Fireworks AI",
        "openai",
        "https://api.fireworks.ai/inference/v1",
        "FIREWORKS_API_KEY",
    ),
    ProviderPreset("xai", "xAI", "openai", "https://api.x.ai/v1", "XAI_API_KEY"),
    ProviderPreset(
        "cerebras", "Cerebras", "openai", "https://api.cerebras.ai/v1", "CEREBRAS_API_KEY"
    ),
    ProviderPreset(
        "dashscope",
        "Alibaba Cloud (Qwen)",
        "openai",
        "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
        "DASHSCOPE_API_KEY",
    ),
    ProviderPreset(
        "openrouter",
        "OpenRouter",
        "openai",
        "https://openrouter.ai/api/v1",
        "OPENROUTER_API_KEY",
        {"headers": {"X-Title": "llm-gateway"}},
        note="daftar /models memuat harga, context & parameter yang didukung",
    ),
    ProviderPreset(
        "jina",
        "Jina AI",
        "openai",
        "https://api.jina.ai/v1",
        "JINA_API_KEY",
        note="embedding & rerank (POST /rerank)",
    ),
    ProviderPreset(
        "lmstudio",
        "LM Studio (LAN)",
        "openai",
        "http://127.0.0.1:1234/v1",
        None,
        dict(_LAN),
        requires_base_url=True,
        note="server di mesin lain; model tidak dihitung sebagai runtime lokal GPU",
    ),
    ProviderPreset(
        "vllm",
        "vLLM / TEI (self-hosted)",
        "openai",
        None,
        None,
        dict(_LAN),
        requires_base_url=True,
        note="OpenAI-compatible; juga /rerank",
    ),
    ProviderPreset(
        "openai-compatible",
        "OpenAI-compatible (umum)",
        "openai",
        None,
        None,
        requires_base_url=True,
        note="isi base_url & api_key_env (atau config.auth=none)",
    ),
    ProviderPreset(
        "anthropic-compatible",
        "Anthropic-compatible (umum)",
        "anthropic",
        None,
        None,
        requires_base_url=True,
    ),
)


def list_presets() -> list[dict[str, Any]]:
    return [p.to_dict() for p in PRESETS]


def get_preset(code: str) -> ProviderPreset:
    for preset in PRESETS:
        if preset.code == code:
            return preset
    names = ", ".join(p.code for p in PRESETS)
    raise NotFound(f"preset provider '{code}' tidak ada (pilihan: {names})", param="preset")
