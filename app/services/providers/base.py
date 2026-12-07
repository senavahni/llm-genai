"""Kontrak tunggal semua provider adapter (remote & lokal)."""

import asyncio
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import TYPE_CHECKING, Any, ClassVar

import httpx2

from app.core.config import valid_provider_key_env
from app.schemas.catalog import ModelConfig, ProviderConfig
from app.schemas.unified import (
    DiscoveredModel,
    ProviderHealth,
    UnifiedChatRequest,
    UnifiedChatResponse,
    UnifiedChunk,
    UnifiedCompletionRequest,
    UnifiedCompletionResponse,
    UnifiedEmbeddingResponse,
    UnifiedImageRequest,
    UnifiedImageResponse,
    UnifiedRerankResponse,
)
from app.utils.errors import CapabilityNotSupported
from app.utils.logger import get_logger

if TYPE_CHECKING:
    from app.core.config import Settings


class BaseProvider(ABC):
    """`http` adalah klien httpx2 bersama (SDK openai/anthropic memakai httpx2).

    Setiap adapter wajib memetakan error native → UpstreamTimeout / UpstreamRateLimited /
    UpstreamError / UpstreamBadRequest (PRD §8.1 langkah 7)."""

    code: ClassVar[str]

    def __init__(self, cfg: ProviderConfig, http: httpx2.AsyncClient, settings: "Settings"):
        self.cfg = cfg
        self.http = http
        self.settings = settings
        self.semaphore = asyncio.Semaphore(max(1, cfg.max_concurrency))
        self.log = get_logger(f"provider.{cfg.code}")

    @property
    def api_key(self) -> str | None:
        if self.cfg.kind == "remote" and not valid_provider_key_env(self.cfg.api_key_env):
            return None  # pertahanan berlapis: registry juga menonaktifkan provider ini
        return self.settings.provider_secret(self.cfg.api_key_env)

    async def startup(self) -> None:  # noqa: B027 - opsional
        """Opsional (mis. warmup)."""

    async def shutdown(self) -> None:  # noqa: B027 - opsional
        """Opsional (tutup klien)."""

    async def health(self) -> ProviderHealth:
        return ProviderHealth(ok=True, detail="no health check")

    # ------------------------------------------------------------------ chat
    @abstractmethod
    async def chat(self, model: ModelConfig, req: UnifiedChatRequest) -> UnifiedChatResponse: ...

    @abstractmethod
    def chat_stream(
        self, model: ModelConfig, req: UnifiedChatRequest
    ) -> AsyncIterator[UnifiedChunk]: ...

    # ------------------------------------------------------- opsional/kapabilitas
    async def completion(
        self, model: ModelConfig, req: UnifiedCompletionRequest
    ) -> UnifiedCompletionResponse:
        raise CapabilityNotSupported(f"Provider {self.cfg.code} tidak mendukung completions")

    def completion_stream(
        self, model: ModelConfig, req: UnifiedCompletionRequest
    ) -> AsyncIterator[UnifiedChunk]:
        raise CapabilityNotSupported(f"Provider {self.cfg.code} tidak mendukung completions")

    async def embed(
        self,
        model: ModelConfig,
        inputs: list[str],
        dimensions: int | None,
        provider_options: dict[str, Any],
    ) -> UnifiedEmbeddingResponse:
        raise CapabilityNotSupported(f"Provider {self.cfg.code} tidak mendukung embeddings")

    async def generate_images(
        self, model: ModelConfig, req: UnifiedImageRequest
    ) -> UnifiedImageResponse:
        raise CapabilityNotSupported(f"Provider {self.cfg.code} tidak mendukung image generation")

    async def rerank(
        self,
        model: ModelConfig,
        query: str,
        documents: list[str],
        top_n: int | None,
        provider_options: dict[str, Any],
    ) -> UnifiedRerankResponse:
        raise CapabilityNotSupported(f"Provider {self.cfg.code} tidak mendukung rerank")

    async def list_models(self) -> list[DiscoveredModel]:
        """Daftar model dari API provider (discovery/impor, MIG-02)."""
        raise CapabilityNotSupported(f"Provider {self.cfg.code} tidak mendukung daftar model")


def drop_none(data: dict[str, Any]) -> dict[str, Any]:
    """Buang key bernilai None (gateway tidak mengirim parameter yang tidak diisi caller)."""
    return {k: v for k, v in data.items() if v is not None}
