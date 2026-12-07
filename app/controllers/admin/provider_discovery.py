from typing import Any

from fastapi import Request

from app.controllers.admin import actor, registry
from app.core.database import SessionLocal
from app.schemas.admin import ProviderImport
from app.schemas.common import AuthContext
from app.services import provider_discovery_service as svc
from app.services.providers.presets import list_presets


async def presets() -> dict[str, Any]:
    return {"data": list_presets(), "next_cursor": None}


async def discover(code: str, request: Request) -> dict[str, Any]:
    async with SessionLocal() as s:
        return {"data": await svc.discover(s, code, registry(request)), "next_cursor": None}


async def import_models(
    code: str, body: ProviderImport, request: Request, auth: AuthContext
) -> dict[str, Any]:
    async with SessionLocal() as s:
        return await svc.import_models(s, actor(request, auth), code, body, registry(request))
