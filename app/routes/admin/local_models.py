from typing import Any

from fastapi import APIRouter, Depends, Request

from app.controllers.admin import local_models as c
from app.schemas.admin import LocalModelInspect, LocalModelRegister
from app.schemas.common import AuthContext
from app.utils.auth import require_admin

router = APIRouter()


@router.get("/local-models")
async def scan_local_models() -> dict[str, Any]:
    """Artefak model di local_models/ & cache Hugging Face + hasil deteksi + status terdaftar."""
    return await c.scan()


@router.post("/local-models/inspect")
async def inspect_local_model(body: LocalModelInspect) -> dict[str, Any]:
    return await c.inspect(body)


@router.post("/local-models/register", status_code=201)
async def register_local_model(
    body: LocalModelRegister, request: Request, auth: AuthContext = Depends(require_admin)
) -> dict[str, Any]:
    return await c.register(body, request, auth)
