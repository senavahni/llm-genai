"""Admin: provider, model, route (TASK-17). Perubahan berlaku tanpa restart: setelah commit
registry gateway di-reload dan (untuk model lokal) katalog runtime di-reload."""

from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings, valid_provider_key_env
from app.models import Model, ModelRoute, ModelRouteTarget, Provider
from app.schemas.adapter_options import validate_model_options
from app.schemas.admin import (
    ModelCreate,
    ModelOut,
    ModelUpdate,
    ProviderCreate,
    ProviderOut,
    ProviderUpdate,
    RouteCreate,
    RouteOut,
    RouteUpdate,
    snapshot,
)
from app.schemas.catalog import derive_tasks
from app.services import audit_service
from app.services.audit_service import Actor
from app.services.pricing import model_pricing, route_pricing
from app.services.project_service import check_if_match
from app.utils.errors import Conflict, InvalidRequestError, NotFound, Unprocessable
from app.utils.logger import get_logger

if TYPE_CHECKING:
    from app.core.registry import ProviderRegistry

log = get_logger(__name__)
ROOT = Path(__file__).resolve().parents[2]


# ------------------------------------------------------------------- helpers
def model_out(model: Model, provider_code: str) -> dict[str, Any]:
    computed = ("provider_code", "tasks")
    data = {c: getattr(model, c) for c in ModelOut.model_fields if c not in computed}
    tasks = derive_tasks(
        model.model_type,
        tools=model.supports_tools,
        vision=model.supports_vision,
        json_mode=model.supports_json_mode,
        fim=model.supports_fim,
        config=model.config,
    )
    return ModelOut.model_validate(
        {**data, "provider_code": provider_code, "tasks": list(tasks)}
    ).model_dump(mode="json")


def route_out(route: ModelRoute) -> dict[str, Any]:
    targets = sorted(
        (
            {"model_alias": t.model.alias, "priority": t.priority, "weight": t.weight}
            for t in route.targets
        ),
        key=lambda t: (t["priority"], t["model_alias"]),
    )
    data = {c: getattr(route, c) for c in RouteOut.model_fields if c != "targets"}
    return RouteOut.model_validate({**data, "targets": targets}).model_dump(mode="json")


async def _provider_codes(session: AsyncSession) -> dict[Any, str]:
    return dict((await session.execute(select(Provider.id, Provider.code))).all())


async def _model(session: AsyncSession, alias: str) -> Model:
    model = (await session.execute(select(Model).where(Model.alias == alias))).scalar_one_or_none()
    if model is None:
        raise NotFound(f"Model '{alias}' tidak ditemukan", param="alias")
    return model


async def _route(session: AsyncSession, alias: str) -> ModelRoute:
    route = (
        await session.execute(
            select(ModelRoute)
            .where(ModelRoute.alias == alias)
            .options(selectinload(ModelRoute.targets).selectinload(ModelRouteTarget.model))
        )
    ).scalar_one_or_none()
    if route is None:
        raise NotFound(f"Route '{alias}' tidak ditemukan", param="alias")
    return route


async def reload_everything(registry: "ProviderRegistry | None", *, runtime: bool) -> list[str]:
    """Reload registry gateway (+ katalog runtime). Kegagalan runtime → peringatan, bukan error
    (data sudah tersimpan; runtime membaca ulang saat start berikutnya)."""
    warnings: list[str] = []
    if registry is not None:
        await registry.reload()
    if runtime and registry is not None:
        provider = local_provider(registry)
        if provider is None:
            warnings.append("runtime_provider_inactive")
        else:
            try:
                status, _ = await provider.runtime_request("POST", "/runtime/catalog/reload")
                if status != 200:
                    warnings.append(f"runtime_catalog_reload_http_{status}")
            except Exception as exc:  # noqa: BLE001
                warnings.append(f"runtime_unreachable:{type(exc).__name__}")
    return warnings


def local_provider(registry: "ProviderRegistry") -> Any:
    for provider in registry.providers.values():
        if hasattr(provider, "runtime_request"):
            return provider
    return None


async def _validate_local(session: AsyncSession, model: Model) -> None:
    """Aturan model lokal: backend wajib, tanpa CPU, artefak ada, total pinned ≤ budget device."""
    if model.device == "remote":
        return
    settings = get_settings()
    if model.device == "cpu" and not settings.allow_cpu_fallback:
        raise Unprocessable(
            "device lokal 'cpu' dilarang (ALLOW_CPU_FALLBACK=false)", param="device"
        )
    if not model.runtime_backend:
        raise Unprocessable("model lokal wajib runtime_backend", param="runtime_backend")
    if model.artifact_path:
        path = Path(model.artifact_path)
        if not (path if path.is_absolute() else ROOT / path).exists():
            raise Unprocessable(
                f"artifact_path tidak ada di disk: {model.artifact_path}", param="artifact_path"
            )
    budgets = {"gpu": settings.gpu_budget_mb, "npu": settings.npu_budget_mb}
    budget = budgets.get(model.device)
    if budget is None or not (model.is_pinned and model.is_enabled):
        return
    others = (
        await session.execute(
            select(Model.alias, Model.vram_mb).where(
                Model.device == model.device,
                Model.is_pinned.is_(True),
                Model.is_enabled.is_(True),
                Model.id != model.id,
            )
        )
    ).all()
    total = sum(v or 0 for _, v in others) + (model.vram_mb or 0)
    if total > budget:
        detail = ", ".join(f"{a}={v or 0}" for a, v in others)
        raise Unprocessable(
            f"Total vram_mb model pinned di {model.device.upper()} {total} MB > budget "
            f"{budget} MB ({detail}{', ' if detail else ''}{model.alias}={model.vram_mb or 0})",
            param="is_pinned",
        )


# ----------------------------------------------------------------- providers
async def list_providers(session: AsyncSession) -> list[dict[str, Any]]:
    rows = (await session.execute(select(Provider).order_by(Provider.code))).scalars().all()
    return [snapshot(ProviderOut, p) for p in rows]


# header yang membawa kredensial tidak boleh disimpan di DB (pakai api_key_env)
_SECRET_HEADERS = frozenset(
    {"authorization", "proxy-authorization", "x-api-key", "api-key", "cookie"}
)


def _validate_remote_provider(api_key_env: str | None, config: dict[str, Any]) -> None:
    from app.core.registry import REMOTE_ADAPTERS

    adapter = config.get("adapter")
    if adapter is not None and adapter not in REMOTE_ADAPTERS:
        raise Unprocessable(
            f"adapter '{adapter}' tidak dikenal (pilihan: {', '.join(REMOTE_ADAPTERS)})",
            param="config.adapter",
        )
    if config.get("auth") not in (None, "none"):
        raise Unprocessable("config.auth hanya boleh 'none' (tanpa API key)", param="config.auth")
    if config.get("auth") != "none" and not valid_provider_key_env(api_key_env):
        raise Unprocessable(
            "api_key_env wajib berupa NAMA env berpola NAMA_API_KEY (mis. DEEPSEEK_API_KEY); "
            "nilainya diisi di .env, bukan dikirim ke API",
            param="api_key_env",
        )
    headers = config.get("headers") or {}
    if not isinstance(headers, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in headers.items()
    ):
        raise Unprocessable("config.headers harus objek string → string", param="config.headers")
    secret = sorted(k for k in headers if k.lower() in _SECRET_HEADERS)
    if secret:
        raise Unprocessable(
            f"header kredensial {secret} tidak boleh disimpan; gunakan api_key_env",
            param="config.headers",
        )
    rerank_path = config.get("rerank_path")
    if rerank_path is not None and not (isinstance(rerank_path, str) and rerank_path[:1] == "/"):
        raise Unprocessable(
            "config.rerank_path harus path diawali '/' (mis. /rerank)", param="config.rerank_path"
        )


async def create_provider(
    session: AsyncSession, actor: Actor, body: ProviderCreate, registry: "ProviderRegistry | None"
) -> dict[str, Any]:
    exists = await session.scalar(select(Provider.id).where(Provider.code == body.code))
    if exists is not None:
        raise Conflict(f"Provider '{body.code}' sudah ada", param="code")
    config = {**body.config, "adapter": body.adapter}
    _validate_remote_provider(body.api_key_env, config)
    provider = Provider(
        code=body.code,
        kind="remote",
        display_name=body.display_name,
        base_url=body.base_url,
        api_key_env=body.api_key_env,
        timeout_seconds=body.timeout_seconds,
        max_concurrency=body.max_concurrency,
        is_enabled=body.is_enabled,
        config=config,
    )
    session.add(provider)
    await session.flush()
    await session.refresh(provider)
    after = snapshot(ProviderOut, provider)
    audit_service.record(session, actor, "provider.create", "provider", body.code, None, after)
    await session.commit()
    await reload_everything(registry, runtime=False)
    return after


async def delete_provider(
    session: AsyncSession, actor: Actor, code: str, registry: "ProviderRegistry | None"
) -> dict[str, Any]:
    provider = (
        await session.execute(select(Provider).where(Provider.code == code))
    ).scalar_one_or_none()
    if provider is None:
        raise NotFound(f"Provider '{code}' tidak ditemukan", param="code")
    if provider.kind != "remote":
        raise Conflict("Provider lokal (runtime) tidak bisa dihapus; nonaktifkan saja")
    used = await session.scalar(
        select(func.count()).select_from(Model).where(Model.provider_id == provider.id)
    )
    if used:
        raise Conflict(
            f"Provider '{code}' masih dipakai {used} model; hapus/pindahkan modelnya dulu"
        )
    before = snapshot(ProviderOut, provider)
    await session.delete(provider)
    audit_service.record(session, actor, "provider.delete", "provider", code, before, None)
    await session.commit()
    await reload_everything(registry, runtime=False)
    return {"deleted": code}


async def update_provider(
    session: AsyncSession,
    actor: Actor,
    code: str,
    body: ProviderUpdate,
    registry: "ProviderRegistry | None",
    if_match: str | None = None,
) -> dict[str, Any]:
    provider = (
        await session.execute(select(Provider).where(Provider.code == code))
    ).scalar_one_or_none()
    if provider is None:
        raise NotFound(f"Provider '{code}' tidak ditemukan", param="code")
    check_if_match(provider.updated_at, if_match)
    changes = body.model_dump(exclude_unset=True)
    if provider.kind == "remote":
        _validate_remote_provider(
            changes.get("api_key_env", provider.api_key_env),
            changes.get("config", provider.config) or {},
        )
    elif "api_key_env" in changes:
        raise Unprocessable("api_key_env provider lokal tidak bisa diubah", param="api_key_env")
    before = snapshot(ProviderOut, provider)
    for field, value in changes.items():
        setattr(provider, field, value)
    await session.flush()
    await session.refresh(provider)
    after = snapshot(ProviderOut, provider)
    audit_service.record(session, actor, "provider.update", "provider", code, before, after)
    await session.commit()
    await reload_everything(registry, runtime=False)
    return after


async def test_provider(code: str, registry: "ProviderRegistry") -> dict[str, Any]:
    provider = registry.get(code)
    if provider is None:
        return {"ok": False, "detail": registry.disabled.get(code, "provider tidak terdaftar")}
    health = await provider.health()
    return health.model_dump(exclude_none=True)


# -------------------------------------------------------------------- models
async def list_models(session: AsyncSession) -> list[dict[str, Any]]:
    codes = await _provider_codes(session)
    rows = (await session.execute(select(Model).order_by(Model.alias))).scalars().all()
    return [model_out(m, codes[m.provider_id]) for m in rows]


async def create_model(
    session: AsyncSession, actor: Actor, body: ModelCreate, registry: "ProviderRegistry | None"
) -> dict[str, Any]:
    validate_model_options(body.config or {})
    provider = (
        await session.execute(select(Provider).where(Provider.code == body.provider))
    ).scalar_one_or_none()
    if provider is None:
        raise InvalidRequestError(f"Provider '{body.provider}' tidak ada", param="provider")
    if (await session.execute(select(ModelRoute.id).where(ModelRoute.alias == body.alias))).first():
        raise Conflict(f"Alias '{body.alias}' sudah dipakai route", param="alias")
    if (await session.execute(select(Model.id).where(Model.alias == body.alias))).first():
        raise Conflict(f"Model '{body.alias}' sudah ada", param="alias")
    values = body.model_dump(exclude_unset=True, exclude={"provider"})
    model = Model(provider_id=provider.id, **values)
    session.add(model)
    await session.flush()
    await session.refresh(model)
    await _validate_local(session, model)
    after = model_out(model, provider.code)
    audit_service.record(session, actor, "model.create", "model", model.alias, None, after)
    await session.commit()
    warnings = await reload_everything(registry, runtime=model.device != "remote")
    return {**after, "warnings": warnings}


async def update_model(
    session: AsyncSession,
    actor: Actor,
    alias: str,
    body: ModelUpdate,
    registry: "ProviderRegistry | None",
    if_match: str | None = None,
) -> dict[str, Any]:
    model = await _model(session, alias)
    check_if_match(model.updated_at, if_match)
    codes = await _provider_codes(session)
    before = model_out(model, codes[model.provider_id])
    changes = body.model_dump(exclude_unset=True)
    if changes.get("config") is not None:
        validate_model_options(changes["config"])
    for field, value in changes.items():
        setattr(model, field, value)
    await session.flush()
    await session.refresh(model)
    await _validate_local(session, model)
    after = model_out(model, codes[model.provider_id])
    action = "model.update"
    if set(changes) == {"is_pinned"} and before["is_pinned"] != after["is_pinned"]:
        action = "model.pin" if after["is_pinned"] else "model.unpin"
    audit_service.record(session, actor, action, "model", alias, before, after)
    await session.commit()
    local = model.device != "remote" or before["device"] != "remote"
    warnings = await reload_everything(registry, runtime=local)
    return {**after, "warnings": warnings}


async def delete_model(
    session: AsyncSession, actor: Actor, alias: str, registry: "ProviderRegistry | None"
) -> dict[str, Any]:
    model = await _model(session, alias)
    routes = (
        (
            await session.execute(
                select(ModelRoute.alias)
                .join(ModelRouteTarget, ModelRouteTarget.route_id == ModelRoute.id)
                .where(ModelRouteTarget.model_id == model.id)
            )
        )
        .scalars()
        .all()
    )
    if routes:
        raise Conflict(
            f"Model '{alias}' masih dipakai route {sorted(routes)}; hapus dari route atau "
            "nonaktifkan model (PATCH is_enabled=false)"
        )
    codes = await _provider_codes(session)
    before = model_out(model, codes[model.provider_id])
    local = model.device != "remote"
    await session.delete(model)
    audit_service.record(session, actor, "model.delete", "model", alias, before, None)
    await session.commit()
    await reload_everything(registry, runtime=local)
    return {"deleted": alias}


# ------------------------------------------------------------------- catalog
async def catalog(session: AsyncSession) -> dict[str, Any]:
    """Satu snapshot untuk pemilih model di Admin Console: provider, SEMUA model (termasuk
    nonaktif) + harga estimasi, dan route + rentang harga kandidat aktifnya."""
    codes = await _provider_codes(session)
    rows = (await session.execute(select(Model).order_by(Model.alias))).scalars().all()
    by_alias = {m.alias: m for m in rows}
    models = [{**model_out(m, codes[m.provider_id]), "pricing": model_pricing(m)} for m in rows]
    routes = []
    for route in await list_routes(session):
        active = [
            by_alias[t["model_alias"]]
            for t in route["targets"]
            if by_alias[t["model_alias"]].is_enabled
        ]
        routes.append({**route, "pricing": route_pricing(active)})
    return {"providers": await list_providers(session), "models": models, "routes": routes}


# -------------------------------------------------------------------- routes
async def list_routes(session: AsyncSession) -> list[dict[str, Any]]:
    rows = (
        (
            await session.execute(
                select(ModelRoute)
                .options(selectinload(ModelRoute.targets).selectinload(ModelRouteTarget.model))
                .order_by(ModelRoute.alias)
            )
        )
        .scalars()
        .all()
    )
    return [route_out(r) for r in rows]


async def _set_targets(session: AsyncSession, route: ModelRoute, targets: list[Any]) -> None:
    aliases = [t.model_alias for t in targets]
    if len(set(aliases)) != len(aliases):
        raise InvalidRequestError("target route duplikat", param="targets")
    models = {
        m.alias: m
        for m in (await session.execute(select(Model).where(Model.alias.in_(aliases)))).scalars()
    }
    missing = [a for a in aliases if a not in models]
    if missing:
        raise InvalidRequestError(f"model target tidak ada: {missing}", param="targets")
    if not any(models[a].is_enabled for a in aliases):
        raise Unprocessable(
            "route wajib punya minimal 1 target model yang enabled", param="targets"
        )
    await session.execute(delete(ModelRouteTarget).where(ModelRouteTarget.route_id == route.id))
    session.add_all(
        ModelRouteTarget(
            route_id=route.id,
            model_id=models[t.model_alias].id,
            priority=t.priority,
            weight=t.weight,
        )
        for t in targets
    )
    await session.flush()


async def create_route(
    session: AsyncSession, actor: Actor, body: RouteCreate, registry: "ProviderRegistry | None"
) -> dict[str, Any]:
    if (await session.execute(select(Model.id).where(Model.alias == body.alias))).first():
        raise Conflict(f"Alias '{body.alias}' sudah dipakai model", param="alias")
    if (await session.execute(select(ModelRoute.id).where(ModelRoute.alias == body.alias))).first():
        raise Conflict(f"Route '{body.alias}' sudah ada", param="alias")
    route = ModelRoute(**body.model_dump(exclude={"targets"}))
    session.add(route)
    await session.flush()
    await _set_targets(session, route, body.targets)
    session.expire(route)
    after = route_out(await _route(session, body.alias))
    audit_service.record(session, actor, "route.create", "route", body.alias, None, after)
    await session.commit()
    await reload_everything(registry, runtime=False)
    return after


async def update_route(
    session: AsyncSession,
    actor: Actor,
    alias: str,
    body: RouteUpdate,
    registry: "ProviderRegistry | None",
    if_match: str | None = None,
) -> dict[str, Any]:
    route = await _route(session, alias)
    check_if_match(route.updated_at, if_match)
    before = route_out(route)
    changes = body.model_dump(exclude_unset=True, exclude={"targets"})
    for field, value in changes.items():
        setattr(route, field, value)
    if body.targets is not None:
        await _set_targets(session, route, body.targets)
        route.updated_at = func.now()  # perubahan target juga mengubah versi route (If-Match)
    await session.flush()
    session.expire(route)
    after = route_out(await _route(session, alias))
    audit_service.record(session, actor, "route.update", "route", alias, before, after)
    await session.commit()
    await reload_everything(registry, runtime=False)
    return after


async def delete_route(
    session: AsyncSession, actor: Actor, alias: str, registry: "ProviderRegistry | None"
) -> dict[str, Any]:
    route = await _route(session, alias)
    before = route_out(route)
    await session.delete(route)
    audit_service.record(session, actor, "route.delete", "route", alias, before, None)
    await session.commit()
    await reload_everything(registry, runtime=False)
    return {"deleted": alias}
