"""Discovery & impor model dari API provider remote (MIG-02).

discover: `provider.list_models()` + alias usulan + status terdaftar.
import:   entri yang cocok glob → baris `models` dalam SATU transaksi (+ audit) lalu satu reload.
Model lokal tidak lewat sini (pakai /admin/local-models)."""

import re
from decimal import Decimal
from fnmatch import fnmatchcase
from typing import TYPE_CHECKING, Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Model, ModelRoute, Provider
from app.schemas.admin import ProviderImport
from app.services import audit_service
from app.services.audit_service import Actor
from app.services.model_service import model_out, reload_everything
from app.utils.errors import NotFound, Unprocessable

if TYPE_CHECKING:
    from app.core.registry import ProviderRegistry
    from app.services.providers.base import BaseProvider

MAX_IMPORT = 200
_ALIAS_BAD = re.compile(r"[^a-z0-9._/-]+")


def alias_for(code: str, model_id: str) -> str:
    """`deepseek` + `DeepSeek-Chat` → `deepseek/deepseek-chat` (pola alias admin)."""
    slug = _ALIAS_BAD.sub("-", model_id.lower()).strip("-/")
    return f"{code}/{slug}"[:128]


async def _remote_provider(session: AsyncSession, code: str) -> Provider:
    provider = (
        await session.execute(select(Provider).where(Provider.code == code))
    ).scalar_one_or_none()
    if provider is None:
        raise NotFound(f"Provider '{code}' tidak ditemukan", param="code")
    if provider.kind != "remote":
        raise Unprocessable(
            "discovery hanya untuk provider remote; model lokal lewat /admin/local-models",
            param="code",
        )
    return provider


def _live(registry: "ProviderRegistry", code: str) -> "BaseProvider":
    provider = registry.get(code)
    if provider is None:
        reason = registry.disabled.get(code, "tidak terdaftar")
        raise Unprocessable(f"Provider '{code}' tidak aktif: {reason}", param="code")
    return provider


async def _discover(
    session: AsyncSession, code: str, registry: "ProviderRegistry"
) -> tuple[Provider, list[dict[str, Any]]]:
    provider = await _remote_provider(session, code)
    found = await _live(registry, code).list_models()
    registered = dict(
        (
            await session.execute(
                select(Model.upstream_name, Model.alias).where(Model.provider_id == provider.id)
            )
        ).all()
    )
    entries = [
        {**m.model_dump(), "alias": alias_for(code, m.id), "registered_as": registered.get(m.id)}
        for m in sorted(found, key=lambda m: m.id)
    ]
    return provider, entries


async def discover(
    session: AsyncSession, code: str, registry: "ProviderRegistry"
) -> list[dict[str, Any]]:
    return (await _discover(session, code, registry))[1]


async def _taken_aliases(session: AsyncSession, aliases: set[str]) -> set[str]:
    models = await session.execute(select(Model.alias).where(Model.alias.in_(aliases)))
    routes = await session.execute(select(ModelRoute.alias).where(ModelRoute.alias.in_(aliases)))
    return set(models.scalars()) | set(routes.scalars())


def _skip_reason(entry: dict[str, Any], taken: set[str]) -> str | None:
    if entry["registered_as"]:
        return "already_registered"
    if entry["model_type"] is None:
        return "unsupported_type"
    if entry["alias"] in taken:
        return "alias_taken"
    return None


def _price(value: float | None) -> Decimal:
    return Decimal(str(value)) if value is not None else Decimal(0)


def _new_model(provider: Provider, entry: dict[str, Any], body: ProviderImport) -> Model:
    return Model(
        provider_id=provider.id,
        alias=entry["alias"],
        upstream_name=entry["id"],
        model_type=entry["model_type"],
        tier=body.tier,
        device="remote",
        supports_streaming=entry["model_type"] == "chat",
        supports_tools=entry["supports_tools"],
        supports_vision=entry["supports_vision"],
        supports_json_mode=entry["supports_json_mode"],
        context_window=entry["context_window"],
        max_output_tokens=entry["max_output_tokens"],
        input_cost_per_mtok=_price(entry["input_cost_per_mtok"]),
        output_cost_per_mtok=_price(entry["output_cost_per_mtok"]),
        is_enabled=body.is_enabled,
        config={},
    )


async def import_models(
    session: AsyncSession,
    actor: Actor,
    code: str,
    body: ProviderImport,
    registry: "ProviderRegistry",
) -> dict[str, Any]:
    provider, entries = await _discover(session, code, registry)
    picked = [e for e in entries if any(fnmatchcase(e["id"], p) for p in body.match)]
    if len(picked) > MAX_IMPORT:
        raise Unprocessable(
            f"{len(picked)} model cocok > batas {MAX_IMPORT}; persempit pola match",
            param="match",
        )
    taken = await _taken_aliases(session, {e["alias"] for e in picked})
    skipped, chosen = [], []
    for entry in picked:
        reason = _skip_reason(entry, taken)
        if reason:
            skipped.append({"id": entry["id"], "reason": reason})
        else:
            chosen.append(entry)
    result: dict[str, Any] = {"imported": [], "skipped": skipped, "warnings": []}
    if body.dry_run or not chosen:
        result["imported"] = [{"id": e["id"], "alias": e["alias"]} for e in chosen]
        result["dry_run"] = body.dry_run
        return result

    models = [_new_model(provider, e, body) for e in chosen]
    session.add_all(models)
    await session.flush()
    for model in models:
        await session.refresh(model)
        after = model_out(model, provider.code)
        audit_service.record(session, actor, "model.create", "model", model.alias, None, after)
        result["imported"].append(after)
    await session.commit()
    unpriced = sum(1 for e in chosen if e["input_cost_per_mtok"] is None)
    if unpriced:
        result["warnings"].append(
            f"pricing_missing:{unpriced} (biaya 0; isi input/output_cost_per_mtok via PATCH)"
        )
    result["warnings"] += await reload_everything(registry, runtime=False)
    result["dry_run"] = False
    return result
