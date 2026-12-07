from fastapi import BackgroundTasks, Request
from fastapi.responses import JSONResponse, Response

from app.controllers.common import admit_and_start, finish_error, get_router, payload_body
from app.schemas.common import AuthContext
from app.schemas.openai_compat import RerankRequest
from app.services.context import RequestCtx
from app.services.rerank_service import RerankService
from app.services.router_service import Capabilities
from app.services.usage_service import usage_service
from app.utils.helper import estimate_tokens


async def create_rerank(
    body: RerankRequest, auth: AuthContext, request: Request, background: BackgroundTasks
) -> Response:
    router = get_router(request)
    documents = body.texts()
    ctx = RequestCtx.from_request(
        request,
        auth,
        endpoint="rerank",
        model=body.model,
        metadata=body.metadata,
        body=payload_body(auth.log_payloads, body),
    )
    candidates = await router.resolve(body.model, auth, Capabilities(model_type="rerank"))
    query_tokens = estimate_tokens(body.query)
    await admit_and_start(ctx, sum(query_tokens + estimate_tokens(d) for d in documents))
    try:
        resp, outcome = await RerankService(router).execute(
            ctx, body.query, documents, body.top_n, body.provider_options(), candidates
        )
    except BaseException as exc:
        await finish_error(ctx, exc)
        raise
    background.add_task(usage_service.finish, ctx, outcome, status="success")
    results = []
    for r in resp.results:
        item: dict[str, object] = {"index": r.index, "relevance_score": r.relevance_score}
        if body.return_documents:
            item["document"] = {"text": documents[r.index]}
        results.append(item)
    tokens = resp.usage.prompt_tokens
    return JSONResponse(
        {
            "object": "list",
            "model": body.model,
            "results": results,
            "usage": {"prompt_tokens": tokens, "total_tokens": tokens},
        },
        headers=ctx.headers(),
    )
