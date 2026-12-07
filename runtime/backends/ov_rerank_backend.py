"""Backend rerank lewat OpenVINO GenAI `TextRerankPipeline` (MIG-02): cross-encoder dan
reranker berbasis decoder (mis. Qwen3-Reranker) di GPU/NPU saja.

Pipeline mengembalikan `top_n` pasangan (indeks, skor) per panggilan; backend menjalankan
dokumen per batch `max_batch` dengan `top_n = max_batch` sehingga SEMUA dokumen mendapat skor,
lalu menggabung, mengurutkan dan memotong ke `top_n` request.

Pipeline mengirim pasangan (query, dokumen) mentah ke model dan TIDAK memakai
`chat_template.jinja`. Reranker decoder (Qwen3-Reranker) butuh prompt yes/no, jadi backend
merakitnya dari `config.query_template` ({query}) dan `config.document_template` ({document});
tanpa keduanya input dikirim apa adanya (benar untuk cross-encoder)."""

import gc
import time
from typing import Any, ClassVar

from app.utils.errors import InputTooLong, InvalidRequestError
from runtime.backends.base import LoadResult, LocalBackend
from runtime.backends.ov_common import (
    cache_dir,
    cache_entries,
    device_kind,
    genai,
    model_path,
    validate_device,
    verify_artifact,
)
from runtime.core.catalog import LocalModelSpec

DEFAULT_MAX_BATCH = 16
DEFAULT_MAX_INPUT_TOKENS = 2048
MAX_DOCUMENTS = 1000


class OVRerankBackend(LocalBackend):
    kind: ClassVar[str] = "openvino_rerank"

    def __init__(self, spec: LocalModelSpec) -> None:
        super().__init__(spec)
        cfg = spec.config
        self.max_batch = max(1, int(cfg.get("max_batch") or DEFAULT_MAX_BATCH))
        self.max_input_tokens = int(cfg.get("max_input_tokens") or DEFAULT_MAX_INPUT_TOKENS)
        self.query_template = str(cfg.get("query_template") or "{query}")
        self.document_template = str(cfg.get("document_template") or "{document}")
        self._pipe: Any = None
        self._tokenizer: Any = None
        self._device: str | None = None

    # ------------------------------------------------------------------ load
    def _config(self, g: Any) -> Any:
        conf = g.TextRerankPipeline.Config()
        conf.top_n = self.max_batch
        conf.max_length = self.max_input_tokens
        return conf

    def _load_sync(self) -> dict[str, Any]:
        g = genai()
        path = model_path(self.spec)
        verify_artifact(self.spec, path)
        device = validate_device(self.spec.config.get("device") or self.spec.device)
        cdir = cache_dir(self.spec)
        before = cache_entries(cdir)
        start = time.perf_counter()
        pipe = g.TextRerankPipeline(str(path), device, self._config(g), CACHE_DIR=str(cdir))
        compile_ms = int((time.perf_counter() - start) * 1000)
        self._pipe, self._tokenizer, self._device = pipe, g.Tokenizer(str(path)), device
        return {
            "compile_ms": compile_ms,
            "cache_hit": before > 0 and cache_entries(cdir) == before,
            "max_batch": self.max_batch,
            "max_input_tokens": self.max_input_tokens,
        }

    async def load(self) -> LoadResult:
        start = time.perf_counter()
        details = await self.run_sync(self._load_sync)
        return LoadResult(
            load_ms=int((time.perf_counter() - start) * 1000),
            device=self.actual_device(),
            details=details,
        )

    async def unload(self) -> None:
        self._pipe = self._tokenizer = None
        await self.run_sync(gc.collect)

    def is_loaded(self) -> bool:
        return self._pipe is not None

    def actual_device(self) -> str:
        return device_kind(self._device) if self._device else self.spec.device

    # ---------------------------------------------------------------- rerank
    @staticmethod
    def _validate(req: dict[str, Any]) -> tuple[str, list[str], int | None]:
        query, docs, top_n = req.get("query"), req.get("documents"), req.get("top_n")
        if not isinstance(query, str) or not query:
            raise InvalidRequestError("Field 'query' wajib berisi teks", param="query")
        if not isinstance(docs, list) or not docs:
            raise InvalidRequestError("Field 'documents' wajib berisi teks", param="documents")
        if len(docs) > MAX_DOCUMENTS:
            raise InvalidRequestError(f"Maksimal {MAX_DOCUMENTS} dokumen", param="documents")
        if not all(isinstance(d, str) and d for d in docs):
            raise InvalidRequestError("Setiap dokumen harus teks tidak kosong", param="documents")
        if top_n is not None and (
            not isinstance(top_n, int) or isinstance(top_n, bool) or top_n < 1
        ):
            raise InvalidRequestError("top_n harus bilangan bulat ≥ 1", param="top_n")
        return query, docs, top_n

    def _count(self, text: str) -> int:
        return int(self._tokenizer.encode(text).input_ids.data.shape[-1])

    def _rerank_sync(self, req: dict[str, Any]) -> dict[str, Any]:
        raw_query, raw_docs, top_n = self._validate(req)
        # replace (bukan format) agar kurung kurawal di teks pengguna tidak ditafsirkan
        query = self.query_template.replace("{query}", raw_query)
        docs = [self.document_template.replace("{document}", d) for d in raw_docs]
        q_tokens = self._count(query)
        pair_tokens = [q_tokens + self._count(d) for d in docs]
        too_long = [i for i, n in enumerate(pair_tokens) if n > self.max_input_tokens]
        if too_long and req.get("truncate") is not True:
            raise InputTooLong(
                f"query + dokumen indeks {too_long[:20]} melebihi {self.max_input_tokens} token; "
                "pecah dokumen atau kirim provider_options.truncate=true",
                param="documents",
            )
        scored: list[tuple[int, float]] = []
        for start in range(0, len(docs), self.max_batch):
            batch = docs[start : start + self.max_batch]
            scored += [(start + i, float(s)) for i, s in self._pipe.rerank(query, batch)]
        scored.sort(key=lambda item: -item[1])
        prompt_tokens = sum(min(n, self.max_input_tokens) for n in pair_tokens)
        out: dict[str, Any] = {
            "object": "list",
            "model": self.spec.upstream_name,
            "results": [{"index": i, "relevance_score": s} for i, s in scored[:top_n]],
            "usage": {"prompt_tokens": prompt_tokens, "total_tokens": prompt_tokens},
        }
        if too_long:
            out["_warnings"] = [f"input_truncated:{len(too_long)}"]
        return out

    async def rerank(self, req: dict[str, Any]) -> dict[str, Any]:
        return await self.run_sync(self._rerank_sync, req)
