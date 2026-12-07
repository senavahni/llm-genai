"""Model lokal dinyalakan manual (RUNTIME_AUTOLOAD=false, default): start runtime tanpa
compile; request ke model yang belum dinyalakan → 503 model_not_started (router fallback)."""

import uuid

import httpx2
import pytest

from app.core.config import get_settings
from app.schemas.catalog import ModelConfig, ProviderConfig
from app.schemas.unified import UnifiedChatRequest, UnifiedMessage
from app.services.providers.local_runtime_provider import LocalRuntimeProvider
from app.utils.errors import ModelNotStarted
from runtime.core.catalog import RuntimeCatalog
from runtime.core.lifespan import build_state
from runtime.device.manager import DeviceManager
from runtime.main import create_runtime_app
from tests.fakes.fake_backend import FakeBackend, spec

TOKEN = {"X-Runtime-Token": get_settings().runtime_token.get_secret_value()}
CHAT = spec("local/chat", 1000, tokens=["Ha", "lo"])
PINNED = spec("local/pin", 500, device="npu", pinned=True)


class _Events:
    def record(self, event: str, **kw) -> None:
        pass

    async def drain(self) -> None:
        pass


def _probe():
    from runtime.device.probe import DeviceInfo, DeviceProbe

    return DeviceProbe(gpu=DeviceInfo(available=True, name="g"), npu=DeviceInfo(available=True))


@pytest.fixture
def manual_app():
    settings = get_settings().model_copy(update={"runtime_autoload": False})
    catalog = RuntimeCatalog(session_factory=None)  # type: ignore[arg-type]
    catalog.set({"chat": CHAT, "pin": PINNED})
    app = create_runtime_app(settings, with_lifespan=False)
    app.state.rt = build_state(settings, _probe(), catalog, _Events(), backend_factory=FakeBackend)  # type: ignore[arg-type]
    yield app
    for m in app.state.rt.managers.values():
        m.close()


def _client(app) -> httpx2.AsyncClient:
    return httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url="http://rt")


def test_autoload_is_off_by_default():
    assert type(get_settings()).model_fields["runtime_autoload"].default is False


async def test_manager_rejects_unstarted_model_without_loading():
    manager = DeviceManager("gpu", 5000, backend_factory=FakeBackend, autoload=False)
    with pytest.raises(ModelNotStarted) as info:
        async with manager.acquire(CHAT):
            pass
    assert info.value.retryable and info.value.http_status == 503
    assert not manager.is_loaded(CHAT.alias)
    await manager.load(CHAT)  # tombol "Nyalakan"
    async with manager.acquire(CHAT) as lease:
        assert lease.load_ms == 0
    manager.close()


async def test_no_warmup_and_ready_without_pinned(manual_app):
    state = manual_app.state.rt
    state.start_warmup()
    assert state.warmup_task is None  # tidak ada compile saat start/reload katalog
    async with _client(manual_app) as c:
        ready = await c.get("/health/ready")
    assert ready.status_code == 200 and ready.json()["status"] == "manual"
    assert ready.json()["pinned"] == {"local/pin": False}


async def test_request_rejected_until_model_turned_on(manual_app):
    async with _client(manual_app) as c:
        body = {"model": "chat", "messages": []}
        off = await c.post("/v1/chat/completions", headers=TOKEN, json=body)
        on = await c.post("/runtime/models/local/chat/load", headers=TOKEN)
        ok = await c.post("/v1/chat/completions", headers=TOKEN, json=body)
        status = (await c.get("/runtime/status", headers=TOKEN)).json()
    assert off.status_code == 503 and off.json()["error"]["code"] == "model_not_started"
    assert "Nyalakan" in off.json()["error"]["message"]
    assert on.json()["loaded"] is True
    assert ok.status_code == 200 and ok.json()["choices"][0]["message"]["content"] == "Halo"
    assert status["autoload"] is False


async def test_gateway_adapter_maps_not_started(manual_app):
    http = httpx2.AsyncClient(transport=httpx2.ASGITransport(app=manual_app))
    cfg = ProviderConfig(
        id=uuid.uuid4(),
        code="openvino",
        kind="local",
        display_name="openvino",
        base_url="http://rt/v1",
        api_key_env="RUNTIME_TOKEN",
    )
    model = ModelConfig(
        id=uuid.uuid4(),
        alias="local/chat",
        provider_code="openvino",
        upstream_name="chat",
        model_type="chat",
        device="gpu",
        runtime_backend="fake",
    )
    req = UnifiedChatRequest(messages=[UnifiedMessage(role="user", content="hi")])
    with pytest.raises(ModelNotStarted):
        await LocalRuntimeProvider(cfg, http, get_settings()).chat(model, req)
