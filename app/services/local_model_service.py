"""Model lokal yang sudah ada di disk (MIG-02): scan, inspect, register.

Registrasi memakai `model_service.create_model` (validasi device/artefak/budget pinned, audit,
reload registry & katalog runtime) sehingga jalurnya sama dengan Admin API `POST /models`."""

import asyncio
import math
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models import Model, Provider
from app.schemas.admin import LocalModelRegister, ModelCreate
from app.services import model_service
from app.services.audit_service import Actor
from app.services.model_inspect import ArtifactInfo, inspect_artifact, resolve_source
from app.utils.errors import Conflict, Unprocessable
from runtime.core.artifacts import sha256_artifact

if TYPE_CHECKING:
    from app.core.registry import ProviderRegistry

ROOT = Path(__file__).resolve().parents[2]
# folder kerja di local_models yang bukan artefak model
EXCLUDED_DIRS = frozenset({"ov_cache", "hf_cache", "convert_deps", "spike"})
WEIGHT_SUFFIXES = (".bin", ".gguf", ".safetensors")
VRAM_OVERHEAD = 1.15  # bobot + KV/aktivasi kasar; ukur ulang dengan scripts/measure_models.py
HEAVY_VRAM_MB = 3000
MB = 1024 * 1024


def _abs(path: str | Path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def hf_hub_dirs(settings: Settings) -> list[Path]:
    """Cache HF proyek (HF_HOME) + cache HF default user (unduhan dari alat lain)."""
    default = os.environ.get("HF_HUB_CACHE") or Path.home() / ".cache" / "huggingface" / "hub"
    return [_abs(settings.hf_home) / "hub", Path(default)]


def allowed_roots(settings: Settings) -> list[Path]:
    return [_abs(settings.models_dir), _abs(settings.hf_home), *hf_hub_dirs(settings)]


def display_path(path: Path) -> str:
    """Path relatif root proyek (portabel, seperti seed) bila di dalam proyek."""
    resolved = path.resolve()
    if resolved.is_relative_to(ROOT):
        return resolved.relative_to(ROOT).as_posix()
    return str(resolved)


def _is_artifact(folder: Path) -> bool:
    markers = ("config.json", "model_index.json", "openvino_model.xml")
    return any((folder / m).exists() for m in markers) or any(folder.glob("*.gguf"))


def _local_candidates(models_dir: Path) -> list[Path]:
    out: list[Path] = []
    for child in sorted(models_dir.iterdir()) if models_dir.is_dir() else []:
        if child.name in EXCLUDED_DIRS:
            continue
        if child.is_file() and child.suffix.lower() == ".gguf":
            out.append(child)
        elif child.is_dir() and _is_artifact(child):
            out.append(child)
        elif child.is_dir():  # wadah: openvino/, gguf/, hf_src/, ...
            out += [
                c
                for c in sorted(child.iterdir())
                if (c.is_dir() and _is_artifact(c)) or c.suffix.lower() == ".gguf"
            ]
    return out


def candidates(settings: Settings) -> list[Path]:
    found = _local_candidates(_abs(settings.models_dir))
    for hub in hf_hub_dirs(settings):
        for repo in sorted(hub.glob("models--*")) if hub.is_dir() else []:
            try:
                found.append(resolve_source(str(repo), allowed_roots(settings)))
            except Exception:  # noqa: BLE001 - snapshot kosong/rusak dilewati saat scan
                continue
    unique: dict[Path, Path] = {}
    for path in found:
        unique.setdefault(path.resolve(), path)
    return list(unique.values())


async def _registered(session: AsyncSession) -> dict[Path, str]:
    rows = (
        await session.execute(
            select(Model.alias, Model.artifact_path).where(Model.artifact_path.is_not(None))
        )
    ).all()
    return {_abs(path).resolve(): alias for alias, path in rows if path}


def _view(info: ArtifactInfo, registered: dict[Path, str]) -> dict[str, Any]:
    path = Path(info.path)
    return {
        **info.to_dict(),
        "path": display_path(path),
        "registered_as": registered.get(path.resolve()),
    }


async def scan(session: AsyncSession, settings: Settings) -> list[dict[str, Any]]:
    infos = await asyncio.to_thread(lambda: [inspect_artifact(p) for p in candidates(settings)])
    registered = await _registered(session)
    return [_view(info, registered) for info in infos]


async def inspect(session: AsyncSession, settings: Settings, source: str) -> dict[str, Any]:
    path = resolve_source(source, allowed_roots(settings))
    info = await asyncio.to_thread(inspect_artifact, path)
    return _view(info, await _registered(session))


def estimate_vram_mb(path: Path) -> int:
    files = [path] if path.is_file() else [p for p in path.rglob("*") if p.is_file()]
    weights = sum(f.stat().st_size for f in files if f.suffix.lower() in WEIGHT_SUFFIXES)
    return int(math.ceil(weights * VRAM_OVERHEAD / MB))


def _check_registrable(info: ArtifactInfo) -> None:
    if info.format == "unknown" or not info.runtime_backend or not info.model_type:
        raise Unprocessable(info.warnings[0] if info.warnings else "format tidak dikenali")
    if info.needs_conversion:
        raise Unprocessable(
            f"{info.name}: perlu konversi ke IR OpenVINO dulu (task {info.convert_task}); "
            "jalankan `manage.py add-local <path> --convert`",
            param="source",
        )


def build_model_create(
    info: ArtifactInfo, body: LocalModelRegister, provider_code: str, sha256: str, vram_mb: int
) -> ModelCreate:
    """Hasil deteksi + override pemanggil → ModelCreate (field yang tidak diketahui dibiarkan
    default DB)."""
    alias = body.alias or info.suggested_alias
    config = {**info.config, "device": body.device.upper(), **body.config}
    tools = info.supports_tools if body.supports_tools is None else body.supports_tools
    if tools and "tool_parser" not in config:
        config["tool_parser"] = "hermes"
    return ModelCreate(
        alias=alias,
        provider=provider_code,
        upstream_name=alias.split("/", 1)[-1],
        model_type=info.model_type,  # type: ignore[arg-type]
        tier=body.tier or ("heavy" if vram_mb > HEAVY_VRAM_MB else "light"),
        supports_streaming=info.supports_streaming,
        supports_tools=tools,
        supports_vision=info.supports_vision
        if body.supports_vision is None
        else body.supports_vision,
        supports_json_mode=info.supports_json_mode,
        supports_fim=info.supports_fim,
        context_window=info.context_window,
        max_output_tokens=info.max_output_tokens,
        embedding_dimensions=info.embedding_dimensions,
        device=body.device,
        runtime_backend=info.runtime_backend,  # type: ignore[arg-type]
        artifact_path=display_path(Path(info.path)),
        artifact_sha256=sha256,
        vram_mb=vram_mb,
        is_pinned=body.is_pinned,
        license=body.license or info.license,
        is_enabled=body.is_enabled,
        config=config,
    )


async def _local_provider_code(session: AsyncSession) -> str:
    code = await session.scalar(select(Provider.code).where(Provider.kind == "local"))
    if code is None:
        raise Unprocessable("provider lokal (runtime) belum ada; jalankan `manage.py seed`")
    return str(code)


def _extra_warnings(info: ArtifactInfo, alias: str, settings: Settings, enabled: bool) -> list[str]:
    out = list(info.warnings)
    out.append("vram_mb = estimasi ukuran bobot; ukur dengan scripts/measure_models.py")
    allowed = settings.runtime_allowed_models
    if enabled and allowed and alias not in allowed:
        out.append(
            f"runtime_whitelist: '{alias}' di luar RUNTIME_ALLOWED_MODELS; tambahkan ke profil "
            "aktif (runtime_allowed_models) lalu apply-profile agar bisa dimuat"
        )
    return out


async def register(
    session: AsyncSession,
    actor: Actor,
    body: LocalModelRegister,
    settings: Settings,
    registry: "ProviderRegistry | None",
) -> dict[str, Any]:
    path = resolve_source(body.source, allowed_roots(settings))
    info = await asyncio.to_thread(inspect_artifact, path)
    _check_registrable(info)
    existing = (await _registered(session)).get(Path(info.path).resolve())
    if existing:
        raise Conflict(f"artefak ini sudah terdaftar sebagai '{existing}'", param="source")
    artifact = Path(info.path)
    sha256, vram_mb = await asyncio.gather(
        asyncio.to_thread(sha256_artifact, artifact), asyncio.to_thread(estimate_vram_mb, artifact)
    )
    create = build_model_create(info, body, await _local_provider_code(session), sha256, vram_mb)
    result = await model_service.create_model(session, actor, create, registry)
    warnings = _extra_warnings(info, create.alias, settings, body.is_enabled)
    return {
        **result,
        "warnings": [*result.get("warnings", []), *warnings],
        "detected": info.to_dict(),
    }
