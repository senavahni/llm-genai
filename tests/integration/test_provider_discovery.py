"""MIG-02: preset → discover → import model provider remote lewat Admin API."""

from decimal import Decimal

import pytest
from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.models import AuditLog, Model
from app.services.key_service import key_service

pytestmark = pytest.mark.integration


@pytest.fixture
async def admin(api):
    async with SessionLocal() as s:
        api.admin_key, _ = await key_service.create_key(
            s, project_id=None, name="adm", role="admin"
        )
    return api


async def _count(alias_like: str) -> int:
    async with SessionLocal() as s:
        return await s.scalar(
            select(func.count()).select_from(Model).where(Model.alias.like(alias_like))
        )


async def test_presets_listed(admin):
    async with admin.client(admin.admin_key) as c:
        r = await c.get("/admin/provider-presets")
    assert r.status_code == 200
    codes = {p["code"] for p in r.json()["data"]}
    assert {"deepseek", "groq", "openrouter", "jina", "vllm"} <= codes


async def test_discover_then_import_matching_models(admin):
    async with admin.client(admin.admin_key) as c:
        found = (await c.get("/admin/providers/openai/discover")).json()["data"]
        by_id = {m["id"]: m for m in found}
        assert by_id["fake-chat-pro"]["alias"] == "openai/fake-chat-pro"
        assert by_id["fake-chat-pro"]["registered_as"] is None

        dry = (
            await c.post(
                "/admin/providers/openai/import", json={"match": ["fake-*"], "dry_run": True}
            )
        ).json()
        assert dry["dry_run"] is True and len(dry["imported"]) == 3
        assert await _count("openai/fake-%") == 0

        r = await c.post("/admin/providers/openai/import", json={"match": ["fake-*"]})
        assert r.status_code == 200, r.text
        body = r.json()
        again = (await c.post("/admin/providers/openai/import", json={"match": ["fake-*"]})).json()
        rediscover = (await c.get("/admin/providers/openai/discover")).json()["data"]

    assert sorted(m["alias"] for m in body["imported"]) == [
        "openai/fake-chat-mini",
        "openai/fake-chat-pro",
        "openai/fake-embed-v2",
    ]
    assert body["skipped"] == [{"id": "fake-whisper", "reason": "unsupported_type"}]
    assert any(w.startswith("pricing_missing:2") for w in body["warnings"])
    assert all(m["is_enabled"] is False for m in body["imported"])
    assert {s["reason"] for s in again["skipped"]} == {"already_registered", "unsupported_type"}
    assert {m["id"]: m for m in rediscover}["fake-chat-pro"]["registered_as"] == (
        "openai/fake-chat-pro"
    )
    # registry di-reload: model baru langsung dikenal gateway
    assert "openai/fake-chat-mini" in admin.app.state.registry.catalog.models

    async with SessionLocal() as s:
        mini = (
            await s.execute(select(Model).where(Model.alias == "openai/fake-chat-mini"))
        ).scalar_one()
        embed = (
            await s.execute(select(Model).where(Model.alias == "openai/fake-embed-v2"))
        ).scalar_one()
        audits = await s.scalar(
            select(func.count())
            .select_from(AuditLog)
            .where(AuditLog.entity_id.like("openai/fake-%"), AuditLog.action == "model.create")
        )
    assert mini.input_cost_per_mtok == Decimal("0.1") and mini.device == "remote"
    assert embed.model_type == "embedding" and embed.supports_streaming is False
    assert audits == 3


async def test_discover_rejects_local_unknown_and_non_admin(admin):
    async with admin.client(admin.admin_key) as c:
        local = await c.get("/admin/providers/openvino/discover")
        unknown = await c.get("/admin/providers/nope/discover")
        client_key = await c.get(
            "/admin/providers/openai/discover", headers={"Authorization": f"Bearer {admin.key}"}
        )
    assert local.status_code == 422
    assert unknown.status_code == 404
    assert client_key.status_code == 403


async def test_model_options_validated_and_tasks_exposed(admin):
    async with admin.client(admin.admin_key) as c:
        bad = await c.patch(
            "/admin/models/openai/gpt-light", json={"config": {"extra_body": {"model": "x"}}}
        )
        ok = await c.patch(
            "/admin/models/openai/gpt-light",
            json={"config": {"extra_body": {"service_tier": "flex"}}},
        )
        bad_provider = await c.patch(
            "/admin/providers/openai", json={"config": {"rerank_path": "rerank"}}
        )
        listed = (
            await c.get("/v1/models", headers={"Authorization": f"Bearer {admin.key}"})
        ).json()
    assert bad.status_code == 422 and bad.json()["error"]["param"] == "config.extra_body"
    assert ok.status_code == 200, ok.text
    assert ok.json()["tasks"] == ["chat", "vision", "tools", "json"]
    assert bad_provider.status_code == 422
    assert all("x_tasks" in m for m in listed["data"])


async def test_import_upstream_failure_writes_nothing(admin):
    admin.providers["openai"].mode = "fail"
    async with admin.client(admin.admin_key) as c:
        r = await c.post("/admin/providers/openai/import", json={"match": ["*"]})
    admin.providers["openai"].mode = "ok"
    assert r.status_code == 502
    assert await _count("openai/fake-%") == 0
