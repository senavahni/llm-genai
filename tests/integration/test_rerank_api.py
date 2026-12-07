"""MIG-02: POST /v1/rerank lewat Gateway (router, izin, kapabilitas, usage)."""

import pytest
from sqlalchemy import select, update

from app.core.database import SessionLocal
from app.models import Model, Request
from tests.integration.conftest import _project_key, drain_finishers

pytestmark = pytest.mark.integration
RERANKER = "local/qwen3-reranker-0.6b"
DOCS = ["harga saham", "kucing tidur", {"text": "kucing makan ikan"}]


async def _enable_reranker(api) -> None:
    async with SessionLocal() as s:
        await s.execute(update(Model).where(Model.alias == RERANKER).values(is_enabled=True))
        await s.commit()
    await api.app.state.registry.reload()


async def test_rerank_local_model_with_documents_and_usage(api):
    await _enable_reranker(api)
    key = await _project_key("rag", ["local/*"])
    async with api.client(key) as c:
        r = await c.post(
            "/v1/rerank",
            json={
                "model": RERANKER,
                "query": "kucing",
                "documents": DOCS,
                "top_n": 2,
                "return_documents": True,
                "provider_options": {"truncate": True},
            },
        )
    await drain_finishers()
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["model"] == RERANKER
    assert [x["index"] for x in data["results"]] == [2, 1]  # FakeProvider: dokumen terakhir teratas
    assert data["results"][0]["document"] == {"text": "kucing makan ikan"}
    assert data["usage"]["prompt_tokens"] == 9
    sent = api.providers["openvino"].requests[-1]
    assert sent["documents"] == ["harga saham", "kucing tidur", "kucing makan ikan"]
    assert sent["top_n"] == 2 and sent["truncate"] is True
    async with SessionLocal() as s:
        row = (await s.execute(select(Request).where(Request.endpoint == "rerank"))).scalar_one()
    assert row.status == "success" and row.prompt_tokens == 9


async def test_rerank_errors(api):
    key = await _project_key("rag2", ["local/*"])
    async with api.client(key) as c:
        disabled = await c.post(
            "/v1/rerank", json={"model": RERANKER, "query": "q", "documents": ["a"]}
        )
        wrong_type = await c.post(
            "/v1/rerank", json={"model": "local/qwen2.5-7b", "query": "q", "documents": ["a"]}
        )
        empty = await c.post("/v1/rerank", json={"model": RERANKER, "query": "q", "documents": []})
    async with api.client(api.key) as c:  # agent-a: tanpa pola local/qwen3-reranker
        not_allowed = await c.post(
            "/v1/rerank", json={"model": "embed-local", "query": "q", "documents": ["a"]}
        )
    await drain_finishers()
    assert disabled.status_code == 400  # model nonaktif (default seed)
    assert wrong_type.status_code == 400
    assert "model_type=rerank" in wrong_type.json()["error"]["message"]
    assert empty.status_code == 400
    assert not_allowed.status_code == 403
