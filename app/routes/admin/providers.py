from typing import Any

from fastapi import APIRouter, Depends, Request

from app.controllers.admin import catalog as c
from app.controllers.admin import provider_discovery as d
from app.schemas.admin import ProviderCreate, ProviderImport, ProviderUpdate
from app.schemas.common import AuthContext
from app.utils.auth import require_admin

router = APIRouter()


@router.get("/providers")
async def list_providers() -> dict[str, Any]:
    return await c.list_providers()


@router.post("/providers", status_code=201)
async def create_provider(
    body: ProviderCreate, request: Request, auth: AuthContext = Depends(require_admin)
) -> dict[str, Any]:
    """Provider remote baru (OpenAI/Anthropic/Gemini-compatible), mis. DeepSeek, Groq."""
    return await c.create_provider(body, request, auth)


@router.patch("/providers/{code}")
async def update_provider(
    code: str, body: ProviderUpdate, request: Request, auth: AuthContext = Depends(require_admin)
) -> dict[str, Any]:
    return await c.update_provider(code, body, request, auth)


@router.delete("/providers/{code}")
async def delete_provider(
    code: str, request: Request, auth: AuthContext = Depends(require_admin)
) -> dict[str, Any]:
    return await c.delete_provider(code, request, auth)


@router.post("/providers/{code}/test")
async def test_provider(code: str, request: Request) -> dict[str, Any]:
    return await c.test_provider(code, request)


@router.get("/provider-presets")
async def provider_presets() -> dict[str, Any]:
    """Isian awal `POST /admin/providers` untuk API populer (DeepSeek, Groq, OpenRouter, …)."""
    return await d.presets()


@router.get("/providers/{code}/discover")
async def discover_models(code: str, request: Request) -> dict[str, Any]:
    """Daftar model dari API provider + alias usulan + status terdaftar."""
    return await d.discover(code, request)


@router.post("/providers/{code}/import")
async def import_models(
    code: str, body: ProviderImport, request: Request, auth: AuthContext = Depends(require_admin)
) -> dict[str, Any]:
    return await d.import_models(code, body, request, auth)
