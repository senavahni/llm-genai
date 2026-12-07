"""/v1/rerank dengan router & fallback (MIG-02): model lokal (`openvino_rerank`) atau provider
remote berformat rerank umum (Jina/Cohere-compatible/vLLM lewat adapter openai).

Opsi gateway: `provider_options.truncate=true` → pasangan query+dokumen yang terlalu panjang
dipotong runtime lokal (+ `X-Gateway-Warning: input_truncated:N`)."""

from typing import Any

from app.schemas.catalog import ModelConfig
from app.schemas.unified import UnifiedRerankResponse
from app.services.context import Outcome, RequestCtx
from app.services.router_service import Router

GATEWAY_RERANK_OPTIONS = frozenset({"truncate"})


def options_for(model: ModelConfig, options: dict[str, Any]) -> dict[str, Any]:
    out = {k: v for k, v in options.items() if k not in GATEWAY_RERANK_OPTIONS}
    if model.is_local and options.get("truncate") is True:
        out["truncate"] = True
    return out


class RerankService:
    def __init__(self, router: Router) -> None:
        self.router = router

    async def execute(
        self,
        ctx: RequestCtx,
        query: str,
        documents: list[str],
        top_n: int | None,
        provider_options: dict[str, Any],
        candidates: list[ModelConfig],
    ) -> tuple[UnifiedRerankResponse, Outcome]:
        async def call(provider: Any, model: ModelConfig) -> UnifiedRerankResponse:
            result: UnifiedRerankResponse = await provider.rerank(
                model, query, documents, top_n, options_for(model, provider_options)
            )
            return result

        resp, _ = await self.router.run_with_fallback(ctx, candidates, call)
        if resp.runtime_meta is not None:
            ctx.warnings += resp.runtime_meta.warnings
        resp.results = [r for r in resp.results if 0 <= r.index < len(documents)][:top_n]
        return resp, Outcome(
            usage=resp.usage, upstream_model=resp.upstream_model, runtime_meta=resp.runtime_meta
        )
