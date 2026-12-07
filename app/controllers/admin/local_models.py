from typing import Any

from fastapi import Request

from app.controllers.admin import actor, optional_registry
from app.core.config import get_settings
from app.core.database import SessionLocal
from app.schemas.admin import LocalModelInspect, LocalModelRegister
from app.schemas.common import AuthContext
from app.services import local_model_service as svc


async def scan() -> dict[str, Any]:
    async with SessionLocal() as s:
        return {"data": await svc.scan(s, get_settings()), "next_cursor": None}


async def inspect(body: LocalModelInspect) -> dict[str, Any]:
    async with SessionLocal() as s:
        return await svc.inspect(s, get_settings(), body.source)


async def register(body: LocalModelRegister, request: Request, auth: AuthContext) -> dict[str, Any]:
    async with SessionLocal() as s:
        return await svc.register(
            s, actor(request, auth), body, get_settings(), optional_registry(request)
        )
