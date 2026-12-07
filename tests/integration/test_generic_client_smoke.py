"""MIG-01: smoke klien generik. Aplikasi baru (bukan MCP/Dashboard) cukup dengan Admin API +
OpenAI SDK resmi: project & key dibuat lewat API, lalu models/chat/stream/embeddings dipanggil
dari SDK; izin di luar pola project ditolak dengan error OpenAI standar."""

import httpx2
import openai
import pytest

from app.core.database import SessionLocal
from app.services.key_service import key_service
from app.utils.streaming import drain_finishers

pytestmark = pytest.mark.integration


async def _provision(api) -> str:
    async with SessionLocal() as s:
        admin_key, _ = await key_service.create_key(s, project_id=None, name="adm", role="admin")
    async with api.client(admin_key) as c:
        project = await c.post(
            "/admin/projects",
            json={
                "slug": "generic-app",
                "name": "Generic App",
                # route butuh pola untuk alias-nya DAN model target yang boleh dipakai
                "allowed_models": [
                    "smart",
                    "anthropic/*",
                    "embed-default",
                    "openai/text-embedding-*",
                ],
            },
        )
        assert project.status_code == 201, project.text
        key = await c.post(
            f"/admin/projects/{project.json()['id']}/keys",
            json={"name": "app", "scopes": ["chat", "embeddings", "models:read"]},
        )
    assert key.status_code == 201, key.text
    return key.json()["key"]


async def test_new_client_end_to_end_with_official_sdk(api):
    key = await _provision(api)
    http = httpx2.AsyncClient(transport=httpx2.ASGITransport(app=api.app))
    client = openai.AsyncOpenAI(
        api_key=key, base_url="http://gw/v1", http_client=http, max_retries=0
    )

    models = await client.models.list()
    ids = {m.id for m in models.data}
    chat = await client.chat.completions.create(
        model="smart", messages=[{"role": "user", "content": "Halo"}]
    )
    stream = await client.chat.completions.create(
        model="smart", messages=[{"role": "user", "content": "Halo"}], stream=True
    )
    text = "".join([c.choices[0].delta.content or "" async for c in stream if c.choices])
    emb = await client.embeddings.create(model="embed-default", input="halo")
    with pytest.raises(openai.PermissionDeniedError):
        await client.chat.completions.create(
            model="openai/gpt-heavy", messages=[{"role": "user", "content": "x"}]
        )
    await drain_finishers()

    assert {"smart", "embed-default"} <= ids and "openai/gpt-heavy" not in ids
    smart = next(m for m in models.data if m.id == "smart")
    assert "chat" in smart.model_extra["x_tasks"]
    assert chat.choices[0].message.content == "Hello!"
    assert text == "Hello!"
    assert len(emb.data[0].embedding) == 3
