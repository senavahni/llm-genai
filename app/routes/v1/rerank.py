from fastapi import APIRouter, BackgroundTasks, Depends, Request
from fastapi.responses import Response

from app.controllers import rerank_controller
from app.schemas.common import AuthContext
from app.schemas.openai_compat import RerankRequest
from app.utils.auth import require_scope

router = APIRouter()


# scope `embeddings` (keluarga retrieval): key lama langsung bisa memakai rerank
@router.post("/rerank", response_model=None)
async def rerank(
    body: RerankRequest,
    request: Request,
    background: BackgroundTasks,
    auth: AuthContext = Depends(require_scope("embeddings")),
) -> Response:
    return await rerank_controller.create_rerank(body, auth, request, background)
