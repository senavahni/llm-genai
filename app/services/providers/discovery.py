"""Parsing daftar model provider → DiscoveredModel (MIG-02)."""

import re
from typing import Any

from app.schemas.unified import DiscoveredModel

# id yang bukan model teks/embedding/rerank (audio, moderasi, dsb.) → dilewati saat impor
_SKIP = re.compile(r"whisper|tts|transcri|audio|speech|moderation|realtime|dall-e|sora|guard")
_IMAGE = re.compile(r"image|flux|stable-diffusion|sdxl|imagen")
MTOK = 1_000_000


def guess_model_type(model_id: str) -> str | None:
    name = model_id.lower()
    if "rerank" in name:
        return "rerank"
    if "embed" in name:
        return "embedding"
    if _SKIP.search(name):
        return None
    if _IMAGE.search(name):
        return "image"
    return "chat"


def _per_mtok(value: Any) -> float | None:
    """Harga per token (string/angka, format OpenRouter) → USD per 1 juta token."""
    try:
        price = float(value)
    except (TypeError, ValueError):
        return None
    return round(price * MTOK, 6) if price >= 0 else None


def parse_openai_model(item: dict[str, Any]) -> DiscoveredModel | None:
    """Item `GET /models` OpenAI-compatible; field kaya (OpenRouter dll.) dipakai bila ada."""
    model_id = item.get("id")
    if not isinstance(model_id, str) or not model_id:
        return None
    params = item.get("supported_parameters")
    modalities = (item.get("architecture") or {}).get("input_modalities")
    pricing = item.get("pricing") or {}
    top = item.get("top_provider") or {}
    context = item.get("context_length") or item.get("context_window") or top.get("context_length")
    return DiscoveredModel(
        id=model_id,
        model_type=guess_model_type(model_id),  # type: ignore[arg-type]
        display_name=item.get("name"),
        context_window=int(context) if context else None,
        max_output_tokens=top.get("max_completion_tokens") or None,
        supports_tools="tools" in (params or ()),
        supports_vision="image" in (modalities or ()),
        supports_json_mode=bool({"response_format", "structured_outputs"} & set(params or ())),
        input_cost_per_mtok=_per_mtok(pricing.get("prompt")),
        output_cost_per_mtok=_per_mtok(pricing.get("completion")),
        reported_capabilities=params is not None or modalities is not None,
    )
