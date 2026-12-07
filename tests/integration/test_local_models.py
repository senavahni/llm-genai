"""MIG-02: daftarkan model lokal yang sudah ada di disk lewat Admin API (scan → register)."""

import json

import pytest
from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models import AuditLog, Model
from app.services.key_service import key_service

pytestmark = pytest.mark.integration

HERMES = '{%- if tools %}<tool_call>{"name": x}</tool_call>{%- endif %}'


def _folder(root, name, files):
    folder = root / name
    folder.mkdir(parents=True)
    for rel, content in files.items():
        path = folder / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content), "utf-8")
    return folder


@pytest.fixture
async def admin(api, tmp_path, monkeypatch):
    models = tmp_path / "models"
    monkeypatch.setattr(get_settings(), "models_dir", str(models))
    monkeypatch.setattr(get_settings(), "hf_home", str(tmp_path / "hf"))
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path / "hub"))
    ir = {"openvino_model.xml": "<net/>", "openvino_model.bin": "x" * 2048}
    _folder(
        models / "openvino",
        "Qwen3-4B-Instruct-int4",
        {
            **ir,
            "chat_template.jinja": HERMES,
            "config.json": {
                "architectures": ["Qwen3ForCausalLM"],
                "max_position_embeddings": 40960,
            },
        },
    )
    _folder(
        models / "openvino",
        "Qwen3-Reranker-0.6B-int4",
        {
            **ir,
            "config.json": {"architectures": ["Qwen3ForCausalLM"]},
        },
    )
    _folder(
        tmp_path / "hub" / "models--Org--Raw" / "snapshots",
        "abc",
        {
            "model.safetensors": "x",
            "config.json": {"architectures": ["LlamaForCausalLM"]},
        },
    )
    async with SessionLocal() as s:
        api.admin_key, _ = await key_service.create_key(
            s, project_id=None, name="adm", role="admin"
        )
    api.models_dir = models
    return api


async def test_scan_then_register_existing_ir(admin):
    async with admin.client(admin.admin_key) as c:
        scan = (await c.get("/admin/local-models")).json()["data"]
        by_name = {m["name"]: m for m in scan}
        assert by_name["Qwen3-4B-Instruct-int4"]["registered_as"] is None
        assert by_name["Qwen3-4B-Instruct-int4"]["tasks"] == ["chat", "tools", "json"]
        assert by_name["Raw"]["needs_conversion"] is True

        path = by_name["Qwen3-4B-Instruct-int4"]["path"]
        r = await c.post("/admin/local-models/register", json={"source": path})
        assert r.status_code == 201, r.text
        body = r.json()
        assert body["alias"] == "local/qwen3-4b-instruct-int4"
        assert body["is_enabled"] is False  # aman: aktif lewat profil / PATCH
        assert any("vram_mb" in w for w in body["warnings"])

        again = await c.post("/admin/local-models/register", json={"source": path})
        assert again.status_code == 409
        rescan = (await c.get("/admin/local-models")).json()["data"]
        assert {m["name"]: m for m in rescan}["Qwen3-4B-Instruct-int4"]["registered_as"] == body[
            "alias"
        ]

    async with SessionLocal() as s:
        model = (await s.execute(select(Model).where(Model.alias == body["alias"]))).scalar_one()
        audit = (
            await s.execute(select(AuditLog).where(AuditLog.entity_id == body["alias"]))
        ).scalar_one()
    assert model.runtime_backend == "openvino_llm"
    assert model.supports_tools and model.config["tool_parser"] == "hermes"
    assert model.context_window == 40960
    assert len(model.artifact_sha256) == 64 and model.vram_mb >= 1
    assert audit.action == "model.create"


async def test_register_reranker_with_overrides(admin):
    async with admin.client(admin.admin_key) as c:
        r = await c.post(
            "/admin/local-models/register",
            json={
                "source": str(admin.models_dir / "openvino" / "Qwen3-Reranker-0.6B-int4"),
                "alias": "local/reranker",
                "config": {"max_input_tokens": 1024},
            },
        )
    assert r.status_code == 201, r.text
    assert r.json()["model_type"] == "rerank"
    assert r.json()["runtime_backend"] == "openvino_rerank"
    assert r.json()["config"]["max_input_tokens"] == 1024


async def test_register_hf_repo_id_needs_conversion(admin):
    async with admin.client(admin.admin_key) as c:
        inspected = await c.post("/admin/local-models/inspect", json={"source": "Org/Raw"})
        r = await c.post("/admin/local-models/register", json={"source": "Org/Raw"})
    assert inspected.status_code == 200
    assert inspected.json()["source_repo"] == "Org/Raw"
    assert r.status_code == 422
    assert "konversi" in r.json()["error"]["message"]


async def test_path_outside_model_roots_rejected(admin, tmp_path):
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    async with admin.client(admin.admin_key) as c:
        r = await c.post("/admin/local-models/inspect", json={"source": str(outside)})
        client_key = await c.get(
            "/admin/local-models", headers={"Authorization": f"Bearer {admin.key}"}
        )
    assert r.status_code == 400
    assert client_key.status_code == 403
