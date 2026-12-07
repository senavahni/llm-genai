"""Opsi adapter per model (MIG-02): kunci `models.config` yang dibaca gateway/adapter.

Kunci lain (konfigurasi runtime lokal: device, max_batch, tool_parser, cache_dir, …) tetap
diizinkan; runtime yang memvalidasinya. Di sini hanya tipe kunci milik gateway yang dicek,
agar salah ketik terlihat saat Admin API menyimpan, bukan saat request pertama gagal."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from app.utils.errors import Unprocessable

# field yang dikendalikan gateway: tidak boleh ditimpa lewat extra_body
_RESERVED_BODY = frozenset({"model", "messages", "prompt", "input", "stream", "stream_options"})


class ModelOptions(BaseModel):
    model_config = ConfigDict(extra="allow")

    # adapter OpenAI-compatible (juga runtime lokal)
    max_tokens_param: Literal["max_tokens", "max_completion_tokens"] | None = None
    drop_params: list[str] = Field(default_factory=list)  # field yang ditolak model upstream
    extra_body: dict[str, Any] = Field(default_factory=dict)  # field tambahan per model
    # adapter Anthropic
    json_mode_strategy: Literal["prefill"] | None = None
    # gateway
    cached_input_cost_per_mtok: float | None = Field(default=None, ge=0)
    tasks: list[Literal["text-to-image", "image-to-image"]] | None = None  # model image
    embedding_instructions: dict[str, str] | None = None
    allowed_sizes: list[str] | None = None
    max_steps: int | None = Field(default=None, ge=1)

    @field_validator("extra_body")
    @classmethod
    def _no_reserved(cls, value: dict[str, Any]) -> dict[str, Any]:
        reserved = sorted(_RESERVED_BODY & set(value))
        if reserved:
            raise ValueError(f"field {reserved} dikendalikan gateway")
        return value


def validate_model_options(config: dict[str, Any]) -> None:
    try:
        ModelOptions.model_validate(config)
    except ValidationError as exc:
        err = exc.errors()[0]
        loc = ".".join(str(part) for part in ("config", *err["loc"]))
        raise Unprocessable(f"{loc}: {err['msg']}", param=loc) from None
