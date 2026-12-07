"""CLI operasional gateway.

python scripts\\manage.py seed [--update-local]
python scripts\\manage.py apply-profile ram16       :: profil operasional (scripts/profiles/)
python scripts\\manage.py create-admin-key --name bootstrap
python scripts\\manage.py create-project --slug agent-a --name "Agent A" --allow "smart,local/*"
python scripts\\manage.py allow-models --project agent-a --patterns "smart,image"
python scripts\\manage.py create-key --project agent-a --name dev [--scopes chat,models:read]
python scripts\\manage.py replay-usage
python scripts\\manage.py retention | export-usage --from .. --to .. --out x.csv
python scripts\\manage.py verify-models [--quick] | clear-ov-cache --yes
python scripts\\manage.py scan-local | add-local <path|org/repo>   :: lihat scripts/manage_models.py
"""

import argparse
import asyncio
import sys
import uuid
from datetime import timedelta
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sqlalchemy import delete, select  # noqa: E402
from sqlalchemy.dialects.postgresql import insert  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402

from app.core.config import ConfigError, get_settings  # noqa: E402
from app.core.database import SessionLocal, dispose_db  # noqa: E402
from app.models import (  # noqa: E402
    AuditLog,
    Model,
    ModelRoute,
    ModelRouteTarget,
    Project,
    Provider,
)
from app.models.api_key import VALID_SCOPES  # noqa: E402
from app.models.project import ProjectAllowedModel  # noqa: E402
from app.services.key_service import key_service  # noqa: E402
from app.utils.helper import utcnow  # noqa: E402

SEED_FILE = ROOT / "scripts" / "seed_models.yaml"
# kunci yaml yang bukan kolom tabel models
_MODEL_NON_COLUMNS = {"provider", "hf_repo", "convert"}
_LOCAL_UPDATE_FIELDS = (
    "provider_id",
    "upstream_name",
    "model_type",
    "tier",
    "device",
    "runtime_backend",
    "artifact_path",
    "artifact_sha256",
    "vram_mb",
    "is_pinned",
    "is_enabled",
    "supports_streaming",
    "supports_tools",
    "supports_vision",
    "supports_json_mode",
    "supports_fim",
    "context_window",
    "max_output_tokens",
    "embedding_dimensions",
    "license",
    "config",
)
# default kolom bila kunci tidak ada di yaml (agar sinkron = isi yaml, bukan sisa nilai lama)
# (is_enabled sengaja tidak di sini: status aktif = state operasional dari profil / Admin API,
# hanya diubah --update-local bila ditulis eksplisit di yaml)
_LOCAL_DEFAULTS: dict[str, Any] = {
    "is_pinned": False,
    "supports_streaming": True,
    "supports_tools": False,
    "supports_vision": False,
    "supports_json_mode": False,
    "supports_fim": False,
    "artifact_sha256": None,
    "embedding_dimensions": None,
    "context_window": None,
    "max_output_tokens": None,
}


def _model_values(item: dict[str, Any], provider_ids: dict[str, Any]) -> dict[str, Any]:
    values = {k: v for k, v in item.items() if k not in _MODEL_NON_COLUMNS}
    values["provider_id"] = provider_ids[item["provider"]]
    config = dict(values.get("config") or {})
    if item.get("hf_repo"):
        config["source"] = {"hf_repo": item["hf_repo"], "convert": bool(item.get("convert"))}
    values["config"] = config
    return values


async def _seed(session: AsyncSession, data: dict[str, Any], update_local: bool) -> None:
    runtime_url = get_settings().runtime_url

    for p in data["providers"]:
        values = dict(p)
        if values.get("base_url") == "${RUNTIME_URL}":
            values["base_url"] = runtime_url
        await session.execute(
            insert(Provider).values(**values).on_conflict_do_nothing(index_elements=["code"])
        )
    provider_ids = {
        code: pid for code, pid in await session.execute(select(Provider.code, Provider.id))
    }

    for item in data["models"]:
        values = _model_values(item, provider_ids)
        await session.execute(
            insert(Model).values(**values).on_conflict_do_nothing(index_elements=["alias"])
        )

    if update_local:
        await _update_local(session, data, provider_ids)

    model_ids = {alias: mid for alias, mid in await session.execute(select(Model.alias, Model.id))}
    for r in data["routes"]:
        await session.execute(
            insert(ModelRoute)
            .values(
                alias=r["alias"],
                description=r.get("description"),
                strategy=r.get("strategy", "priority"),
            )
            .on_conflict_do_nothing(index_elements=["alias"])
        )
        route_id = (
            await session.execute(select(ModelRoute.id).where(ModelRoute.alias == r["alias"]))
        ).scalar_one()
        for t in r["targets"]:
            await session.execute(
                insert(ModelRouteTarget)
                .values(
                    route_id=route_id,
                    model_id=model_ids[t["model"]],
                    priority=t.get("priority", 1),
                    weight=t.get("weight", 1),
                )
                .on_conflict_do_nothing()
            )
    await session.commit()

    n_local = len([m for m in data["models"] if m.get("device", "remote") != "remote"])
    db_local = (
        (await session.execute(select(Model.alias).where(Model.device != "remote"))).scalars().all()
    )
    db_routes = (await session.execute(select(ModelRoute.alias))).scalars().all()
    print(
        f"seed OK: {len(provider_ids)} provider, {len(db_local)} model lokal "
        f"(yaml: {n_local}), {len(db_routes)} route"
    )


async def _update_local(
    session: AsyncSession, data: dict[str, Any], provider_ids: dict[str, Any]
) -> None:
    """Samakan model lokal di DB dengan yaml (semua kolom katalog), nonaktifkan model lokal yang
    sudah tidak ada di yaml. Setiap perubahan dicatat di audit_logs."""
    changed = 0
    in_yaml: set[str] = set()
    for item in data["models"]:
        if item.get("device", "remote") == "remote":
            continue
        in_yaml.add(item["alias"])
        desired = {**_LOCAL_DEFAULTS, **_model_values(item, provider_ids)}
        model = (
            await session.execute(select(Model).where(Model.alias == item["alias"]))
        ).scalar_one()
        before = {f: getattr(model, f) for f in _LOCAL_UPDATE_FIELDS}
        after = {f: desired.get(f, before[f]) for f in _LOCAL_UPDATE_FIELDS}
        if before["runtime_backend"] == "retired" and "is_enabled" not in item:
            # migrasi 0002: model katalog lama yang kembali dengan backend nyata → aktifkan
            after["is_enabled"] = True
        if _audit_change(session, model, before, after, "model.update_local"):
            changed += 1
    stale = (
        (
            await session.execute(
                select(Model).where(Model.device != "remote", Model.is_enabled.is_(True))
            )
        )
        .scalars()
        .all()
    )
    for model in stale:
        if model.alias not in in_yaml:
            before = {"is_enabled": True}
            if _audit_change(session, model, before, {"is_enabled": False}, "model.disable_local"):
                changed += 1
    print(f"--update-local: {changed} model diperbarui")
    await session.flush()
    await _prune_disabled_local_targets(session)


async def _prune_disabled_local_targets(session: AsyncSession) -> None:
    """Hapus target route yang menunjuk model lokal nonaktif (katalog lama), dengan audit."""
    rows = (
        await session.execute(
            select(ModelRouteTarget, ModelRoute.alias, Model.alias)
            .join(ModelRoute, ModelRoute.id == ModelRouteTarget.route_id)
            .join(Model, Model.id == ModelRouteTarget.model_id)
            .where(Model.device != "remote", Model.is_enabled.is_(False))
        )
    ).all()
    for target, route_alias, model_alias in rows:
        await session.delete(target)
        session.add(
            AuditLog(
                actor_key_id=None,
                action="route.remove_target",
                entity_type="model_route",
                entity_id=str(target.route_id),
                before={"route": route_alias, "model": model_alias},
                after=None,
            )
        )
        print(f"  route.remove_target: {route_alias} → {model_alias}")
    await session.flush()
    empty = (
        (
            await session.execute(
                select(ModelRoute.alias).where(
                    ~select(ModelRouteTarget.route_id)
                    .where(ModelRouteTarget.route_id == ModelRoute.id)
                    .exists()
                )
            )
        )
        .scalars()
        .all()
    )
    for alias in empty:
        print(f"  ! route '{alias}' tidak punya target lagi (hapus/ubah lewat Admin API)")


def _audit_change(
    session: AsyncSession,
    model: Model,
    before: dict[str, Any],
    after: dict[str, Any],
    action: str,
) -> bool:
    if before == after:
        return False
    for f, v in after.items():
        setattr(model, f, v)
    session.add(
        AuditLog(
            actor_key_id=None,  # actor = system
            action=action,
            entity_type="model",
            entity_id=str(model.id),
            before={"alias": model.alias, **_jsonable(before)},
            after={"alias": model.alias, **_jsonable(after)},
        )
    )
    print(f"  {action}: {model.alias}")
    return True


def _jsonable(values: dict[str, Any]) -> dict[str, Any]:
    return {k: str(v) if isinstance(v, uuid.UUID) else v for k, v in values.items()}


async def cmd_seed(args: argparse.Namespace) -> None:
    data = yaml.safe_load(Path(args.file).read_text(encoding="utf-8"))
    async with SessionLocal() as session:
        await _seed(session, data, args.update_local)


def _print_key(full_key: str) -> None:
    print("\n  " + full_key + "\n")
    print("Simpan key ini sekarang: key TIDAK disimpan dan tidak dapat ditampilkan lagi.")


async def cmd_create_admin_key(args: argparse.Namespace) -> None:
    async with SessionLocal() as session:
        full_key, key = await key_service.create_key(
            session, project_id=None, name=args.name, role="admin"
        )
    print(f"admin key dibuat: id={key.id} prefix={key.key_prefix}")
    _print_key(full_key)


async def cmd_create_project(args: argparse.Namespace) -> None:
    async with SessionLocal() as session:
        project = Project(
            slug=args.slug, name=args.name, owner=args.owner, description=args.description
        )
        session.add(project)
        await session.flush()
        patterns = _patterns(args.allow)
        session.add_all(
            ProjectAllowedModel(project_id=project.id, model_pattern=p) for p in patterns
        )
        await session.commit()
        print(f"project dibuat: id={project.id} slug={project.slug} allow={patterns or '-'}")
    if not patterns:
        print("PERINGATAN: tanpa pola model, semua request project ini ditolak (allow-models).")


# kolom model yang boleh diatur profil (state operasional, bukan fakta model)
_PROFILE_MODEL_FIELDS = ("is_enabled", "is_pinned")
ENV_FILE = ROOT / ".env"


def set_env_value(path: Path, key: str, value: str) -> bool:
    """Set `KEY=value` di file .env (ganti baris aktif yang ada, atau tambah di akhir).
    Baris lain (termasuk secret) tidak disentuh. Kembalikan True bila file berubah."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    wanted = f"{key}={value}"
    idx = next((i for i, ln in enumerate(lines) if ln.split("=", 1)[0].strip() == key), None)
    if (idx is not None and lines[idx] == wanted) or (idx is None and not value):
        return False
    if idx is None:
        lines.append(wanted)
    else:
        lines[idx] = wanted
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return True


async def _apply_profile(session: AsyncSession, profile: dict[str, Any]) -> int:
    """Terapkan profil operasional (model aktif/pinned + route) dalam SATU transaksi, setiap
    perubahan dicatat di audit_logs. Validasi semua dulu; error → tidak ada yang berubah."""
    name = profile.get("name", "?")
    models = {m.alias: m for m in (await session.execute(select(Model))).scalars()}
    wanted_models: dict[str, dict[str, Any]] = profile.get("models") or {}
    for alias, values in wanted_models.items():
        if alias not in models:
            raise SystemExit(f"profil {name}: model '{alias}' tidak ada di DB (jalankan seed)")
        bad = set(values) - set(_PROFILE_MODEL_FIELDS)
        if bad:
            raise SystemExit(f"profil {name}: field {sorted(bad)} tidak boleh diatur profil")

    def enabled_after(alias: str) -> bool:
        return bool(wanted_models.get(alias, {}).get("is_enabled", models[alias].is_enabled))

    for alias in profile.get("runtime_allowed_models") or []:
        if alias not in models or models[alias].device == "remote":
            raise SystemExit(f"profil {name}: runtime_allowed_models '{alias}' bukan model lokal")
        if not enabled_after(alias):
            raise SystemExit(f"profil {name}: runtime_allowed_models '{alias}' nonaktif")

    routes = {r.alias: r for r in (await session.execute(select(ModelRoute))).scalars()}
    for r in profile.get("routes") or []:
        if r["alias"] not in routes:
            raise SystemExit(f"profil {name}: route '{r['alias']}' tidak ada di DB")
        for t in r.get("targets") or []:
            if t["model"] not in models:
                raise SystemExit(
                    f"profil {name}: route {r['alias']} → model '{t['model']}' tak ada"
                )
            # route yang tetap aktif tidak boleh menunjuk model nonaktif (route nonaktif boleh:
            # targetnya disimpan untuk diaktifkan lagi nanti)
            if r.get("is_enabled", routes[r["alias"]].is_enabled) and not enabled_after(t["model"]):
                raise SystemExit(
                    f"profil {name}: route {r['alias']} menunjuk model nonaktif '{t['model']}'"
                )
    listed = {r["alias"] for r in profile.get("routes") or []}
    alias_by_id_all = {m.id: alias for alias, m in models.items()}
    for alias, route in routes.items():
        if alias in listed or not route.is_enabled:
            continue
        targets = (
            await session.execute(
                select(ModelRouteTarget.model_id).where(ModelRouteTarget.route_id == route.id)
            )
        ).scalars()
        off = [alias_by_id_all[t] for t in targets if not enabled_after(alias_by_id_all[t])]
        if off:
            print(
                f"  PERINGATAN: route {alias} (tidak diatur profil) menunjuk model nonaktif {off}"
            )

    changed = 0
    # provider: hanya is_enabled (mis. matikan runtime lokal `openvino` di profil remote-only)
    providers = {p.code: p for p in (await session.execute(select(Provider))).scalars()}
    for code, values in (profile.get("providers") or {}).items():
        if code not in providers:
            raise SystemExit(f"profil {name}: provider '{code}' tidak ada di DB")
        if set(values) - {"is_enabled"}:
            raise SystemExit(f"profil {name}: provider hanya boleh mengatur is_enabled")
        provider = providers[code]
        if provider.is_enabled != bool(values["is_enabled"]):
            before = {"code": code, "is_enabled": provider.is_enabled}
            provider.is_enabled = bool(values["is_enabled"])
            session.add(
                AuditLog(
                    actor_key_id=None,
                    action=f"provider.profile:{name}",
                    entity_type="provider",
                    entity_id=code,
                    before=before,
                    after={"code": code, "is_enabled": provider.is_enabled},
                )
            )
            print(f"  provider.profile:{name}: {code}")
            changed += 1
    action = f"model.profile:{name}"
    for alias, values in wanted_models.items():
        model = models[alias]
        before = {f: getattr(model, f) for f in values}
        if _audit_change(session, model, before, dict(values), action):
            changed += 1

    alias_by_id = {m.id: alias for alias, m in models.items()}
    for r in profile.get("routes") or []:
        route = routes[r["alias"]]
        current = (
            (
                await session.execute(
                    select(ModelRouteTarget).where(ModelRouteTarget.route_id == route.id)
                )
            )
            .scalars()
            .all()
        )
        before_targets = sorted((alias_by_id[t.model_id], t.priority, t.weight) for t in current)
        after_targets = before_targets
        if r.get("targets") is not None:
            after_targets = sorted(
                (t["model"], int(t.get("priority", 1)), int(t.get("weight", 1)))
                for t in r["targets"]
            )
        enabled = bool(r.get("is_enabled", route.is_enabled))
        if after_targets == before_targets and enabled == route.is_enabled:
            continue
        if after_targets != before_targets:
            for t in current:
                await session.delete(t)
            await session.flush()
            session.add_all(
                ModelRouteTarget(route_id=route.id, model_id=models[m].id, priority=p, weight=w)
                for m, p, w in after_targets
            )
        before = {"is_enabled": route.is_enabled, "targets": [list(t) for t in before_targets]}
        route.is_enabled = enabled
        session.add(
            AuditLog(
                actor_key_id=None,
                action=f"route.profile:{name}",
                entity_type="model_route",
                entity_id=str(route.id),
                before={"alias": route.alias, **before},
                after={
                    "alias": route.alias,
                    "is_enabled": enabled,
                    "targets": [list(t) for t in after_targets],
                },
            )
        )
        print(f"  route.profile:{name}: {route.alias}")
        changed += 1
    await session.commit()
    return changed


async def cmd_apply_profile(args: argparse.Namespace) -> None:
    path = Path(args.file)
    if not path.is_file():
        path = ROOT / "scripts" / "profiles" / f"{args.file}.yaml"
    profile = yaml.safe_load(path.read_text(encoding="utf-8"))
    async with SessionLocal() as session:
        changed = await _apply_profile(session, profile)
    print(f"profil {profile.get('name')}: {changed} perubahan")
    # whitelist runtime ikut profil; kosong = tanpa pembatasan (profil lama)
    allowed = ",".join(profile.get("runtime_allowed_models") or [])
    if set_env_value(ENV_FILE, "RUNTIME_ALLOWED_MODELS", allowed):
        print(f"  .env: RUNTIME_ALLOWED_MODELS={allowed or '(kosong: semua model enabled)'}")
        changed += 1
    if changed:
        print(
            "Muat ulang katalog: POST /admin/cache/reload (key admin), atau restart "
            "(scripts\\stop-all.bat --keep-db lalu scripts\\start-all.bat)"
        )


async def cmd_allow_models(args: argparse.Namespace) -> None:
    async with SessionLocal() as session:
        project = (
            await session.execute(select(Project).where(Project.slug == args.project))
        ).scalar_one_or_none()
        if project is None:
            raise SystemExit(f"project '{args.project}' tidak ditemukan")
        await session.execute(
            delete(ProjectAllowedModel).where(ProjectAllowedModel.project_id == project.id)
        )
        patterns = _patterns(args.patterns)
        session.add_all(
            ProjectAllowedModel(project_id=project.id, model_pattern=p) for p in patterns
        )
        session.add(
            AuditLog(
                actor_key_id=None,
                action="project.allowed_models",
                entity_type="project",
                entity_id=str(project.id),
                after={"slug": project.slug, "patterns": patterns},
            )
        )
        await session.commit()
    key_service.invalidate()
    print(f"{args.project}: pola model = {patterns or '(kosong: semua ditolak)'}")


def _patterns(raw: str | None) -> list[str]:
    return list(dict.fromkeys(p.strip() for p in (raw or "").split(",") if p.strip()))


async def cmd_replay_usage(args: argparse.Namespace) -> None:
    from app.services.usage_service import usage_service

    ok, failed = await usage_service.replay()
    print(f"replay usage: {ok} record tertulis, {failed} gagal")
    if failed:
        print(f"record gagal tetap di {usage_service.fallback_path}")


async def cmd_create_key(args: argparse.Namespace) -> None:
    async with SessionLocal() as session:
        project = (
            await session.execute(select(Project).where(Project.slug == args.project))
        ).scalar_one_or_none()
        if project is None:
            raise SystemExit(f"project '{args.project}' tidak ditemukan")
        scopes = [s.strip() for s in args.scopes.split(",")] if args.scopes else VALID_SCOPES
        expires_at = utcnow() + timedelta(days=args.expires_days) if args.expires_days else None
        full_key, key = await key_service.create_key(
            session,
            project_id=project.id,
            name=args.name,
            scopes=scopes,
            rpm_limit=args.rpm,
            tpm_limit=args.tpm,
            expires_at=expires_at,
        )
    print(
        f"key dibuat: id={key.id} prefix={key.key_prefix} project={project.slug} "
        f"scopes={','.join(key.scopes)}"
    )
    _print_key(full_key)


async def cmd_retention(args: argparse.Namespace) -> None:
    from app.services.maintenance_service import maintenance_service

    result = await maintenance_service.run_retention(include_orphans=not args.no_orphans)
    for table, count in result["counts"].items():
        print(f"  {table:<22} {count:>8} dihapus")
    print(f"retensi selesai dalam {result['duration_ms']} ms")


async def cmd_export_usage(args: argparse.Namespace) -> None:
    import csv
    from datetime import date

    from app.models import UsageDaily

    start, end = date.fromisoformat(args.date_from), date.fromisoformat(args.date_to)
    async with SessionLocal() as session:
        stmt = (
            select(UsageDaily, Project.slug)
            .join(Project, Project.id == UsageDaily.project_id)
            .where(UsageDaily.day >= start, UsageDaily.day <= end)
            .order_by(UsageDaily.day, Project.slug, UsageDaily.model_alias)
        )
        if args.project:
            stmt = stmt.where(Project.slug == args.project)
        rows = (await session.execute(stmt)).all()
    columns = [
        "day", "project", "model_alias", "provider_code", "request_count", "success_count",
        "error_count", "prompt_tokens", "completion_tokens", "image_count", "cost_usd",
    ]  # fmt: skip
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(columns)
        for usage, slug in rows:
            values = [getattr(usage, c) for c in columns[2:]]
            values[-1] = format(usage.cost_usd.normalize(), "f")  # Decimal tanpa notasi 0E-8
            writer.writerow([usage.day.isoformat(), slug, *values])
    print(f"{len(rows)} baris → {args.out}")


async def cmd_verify_models(args: argparse.Namespace) -> None:
    from runtime.core.artifacts import sha256_artifact

    async with SessionLocal() as session:
        models = (
            (
                await session.execute(
                    select(Model).where(Model.device != "remote", Model.is_enabled.is_(True))
                )
            )
            .scalars()
            .all()
        )
    allowed = set(get_settings().runtime_allowed_models)
    if allowed:
        skipped = sorted(m.alias for m in models if not {m.alias, m.upstream_name} & allowed)
        models = [m for m in models if {m.alias, m.upstream_name} & allowed]
        for alias in skipped:
            print(f"DILEWATI {alias}: di luar RUNTIME_ALLOWED_MODELS")
    problems = 0
    for m in sorted(models, key=lambda x: x.alias):
        path = Path(m.artifact_path or "")
        path = path if path.is_absolute() else ROOT / path
        if not m.artifact_path or not path.exists():
            print(f"HILANG   {m.alias}: {m.artifact_path}")
            problems += 1
            continue
        if args.quick or not m.artifact_sha256:
            print(f"ADA      {m.alias}" + ("" if args.quick else " (sha256 belum tercatat)"))
            continue
        digest = await asyncio.to_thread(sha256_artifact, path)
        if digest != m.artifact_sha256:
            print(f"BERUBAH  {m.alias}: sha256 {digest[:12]}… != katalog {m.artifact_sha256[:12]}…")
            problems += 1
        else:
            print(f"OK       {m.alias}")
    if problems:
        raise SystemExit(f"{problems} model bermasalah")


async def cmd_clear_ov_cache(args: argparse.Namespace) -> None:
    from app.services.maintenance_service import clear_ov_cache

    if not args.yes:
        raise SystemExit(
            "Compile ulang NPU/GPU memakan waktu (SD ±2 menit). Ulangi dengan --yes untuk lanjut."
        )
    print(f"{clear_ov_cache()} file cache dihapus")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="manage.py")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("seed", help="seed providers, models, routes (idempoten)")
    p.add_argument(
        "--update-local",
        action="store_true",
        help="perbarui vram_mb/artifact_sha256/config model lokal dari yaml",
    )
    p.add_argument("--file", default=str(SEED_FILE))
    p.set_defaults(func=cmd_seed)

    p = sub.add_parser("create-admin-key", help="buat admin key (bootstrap)")
    p.add_argument("--name", required=True)
    p.set_defaults(func=cmd_create_admin_key)

    p = sub.add_parser("create-project")
    p.add_argument("--slug", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--owner")
    p.add_argument("--description")
    p.add_argument("--allow", help="pola model/route yang diizinkan, dipisah koma (glob)")
    p.set_defaults(func=cmd_create_project)

    p = sub.add_parser(
        "apply-profile", help="terapkan profil operasional (model aktif + route), mis. ram16"
    )
    p.add_argument("file", help="nama profil di scripts/profiles/ (ram16, full) atau path yaml")
    p.set_defaults(func=cmd_apply_profile)

    p = sub.add_parser("allow-models", help="ganti pola model/route yang diizinkan project")
    p.add_argument("--project", required=True, help="slug project")
    p.add_argument("--patterns", required=True, help="dipisah koma, mis. 'smart,code,local/*'")
    p.set_defaults(func=cmd_allow_models)

    p = sub.add_parser("replay-usage", help="tulis ulang logs/usage_fallback.jsonl ke DB")
    p.set_defaults(func=cmd_replay_usage)

    p = sub.add_parser("create-key", help="buat client key untuk project")
    p.add_argument("--project", required=True, help="slug project")
    p.add_argument("--name", required=True)
    p.add_argument("--scopes", help=f"dipisah koma; default semua: {','.join(VALID_SCOPES)}")
    p.add_argument("--rpm", type=int)
    p.add_argument("--tpm", type=int)
    p.add_argument("--expires-days", type=int)
    p.set_defaults(func=cmd_create_key)

    p = sub.add_parser("retention", help="jalankan retensi data sekarang (TASK-19)")
    p.add_argument("--no-orphans", action="store_true", help="lewati sapu file gambar yatim")
    p.set_defaults(func=cmd_retention)

    p = sub.add_parser("export-usage", help="ekspor usage_daily ke CSV")
    p.add_argument("--from", dest="date_from", required=True, help="YYYY-MM-DD")
    p.add_argument("--to", dest="date_to", required=True, help="YYYY-MM-DD")
    p.add_argument("--out", required=True)
    p.add_argument("--project", help="slug project (opsional)")
    p.set_defaults(func=cmd_export_usage)

    p = sub.add_parser("verify-models", help="cek artefak model lokal enabled (ada + sha256)")
    p.add_argument("--quick", action="store_true", help="hanya cek keberadaan (tanpa sha256)")
    p.set_defaults(func=cmd_verify_models)

    p = sub.add_parser("clear-ov-cache", help="hapus cache compile OpenVINO (manual)")
    p.add_argument("--yes", action="store_true", help="konfirmasi (compile ulang NPU lama)")
    p.set_defaults(func=cmd_clear_ov_cache)

    from scripts.manage_models import register_parsers  # MIG-02: scan-local, add-local, ...

    register_parsers(sub)
    return parser


async def _run(args: argparse.Namespace) -> None:
    try:
        await args.func(args)
    finally:
        await dispose_db()


def main() -> None:
    args = build_parser().parse_args()
    try:
        asyncio.run(_run(args))
    except ConfigError as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    main()
