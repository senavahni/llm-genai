"""Subcommand manage.py untuk menambah model dengan mudah (MIG-02).

python scripts\\manage.py scan-local
python scripts\\manage.py add-local local_models\\openvino\\Qwen3-4B-Instruct-2507-int4 --enable
python scripts\\manage.py add-local Qwen/Qwen3-Reranker-0.6B --convert          :: dari cache HF
python scripts\\manage.py add-local D:\\models\\llama-3.2-3b-q4_k_m.gguf --dry-run
python scripts\\manage.py add-provider deepseek                 :: lalu isi DEEPSEEK_API_KEY
python scripts\\manage.py discover-models deepseek
python scripts\\manage.py import-models deepseek --match "deepseek-*" --dry-run
"""

import argparse
import json
import os
import subprocess
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.core.registry import ProviderRegistry
from app.schemas.admin import LocalModelRegister, ProviderCreate, ProviderImport
from app.services import local_model_service as local
from app.services import model_service as catalog
from app.services import provider_discovery_service as discovery
from app.services.audit_service import Actor
from app.services.model_inspect import ArtifactInfo, inspect_artifact, resolve_source, slug
from app.services.providers.presets import PRESETS, get_preset
from app.utils.errors import GatewayError

ROOT = Path(__file__).resolve().parents[1]
OV_DIR = ROOT / "local_models" / "openvino"


def _status(item: dict[str, Any]) -> str:
    if item["registered_as"]:
        return f"TERDAFTAR {item['registered_as']}"
    if item["format"] == "unknown":
        return "TIDAK DIDUKUNG"
    return "PERLU KONVERSI" if item["needs_conversion"] else "BARU"


async def cmd_scan_local(args: argparse.Namespace) -> None:
    async with SessionLocal() as session:
        items = await local.scan(session, get_settings())
    if not args.all:
        items = [i for i in items if not i["registered_as"]]
    for item in items:
        tasks = ",".join(item["tasks"]) or "-"
        print(f"{_status(item):<34} {item['name']:<34} {tasks:<32} {item['path']}")
        for warning in item["warnings"] if args.verbose else []:
            print(f"    ! {warning}")
    print(f"{len(items)} artefak" + ("" if args.all else " belum terdaftar (--all: semua)"))


# ------------------------------------------------------------- konversi
def default_weight_format(info: ArtifactInfo) -> str:
    return "int4" if info.model_type == "chat" else "int8"


def convert_command(info: ArtifactInfo, out: Path, weight_format: str) -> list[str]:
    """Perintah optimum-cli generik (tanpa trust_remote_code, PRD §11.7)."""
    exe = Path(sys.executable).with_name("Scripts") / "optimum-cli.exe"
    base = [str(exe)] if exe.exists() else [sys.executable, "-m", "optimum.commands.optimum_cli"]
    task = ["--task", info.convert_task] if info.convert_task else []
    return [
        *base,
        "export",
        "openvino",
        "--model",
        info.path,
        *task,
        "--weight-format",
        weight_format,
        str(out),
    ]


def build_convert_target(info: ArtifactInfo, weight_format: str, base: Path = OV_DIR) -> Path:
    return base / f"{slug(info.name)}-{weight_format}"


def convert(info: ArtifactInfo, weight_format: str | None) -> Path:
    fmt = weight_format or default_weight_format(info)
    out = build_convert_target(info, fmt)
    if out.exists() and any(out.glob("openvino*.xml")):
        print(f"IR sudah ada, konversi dilewati: {out}")
        return out
    cmd = convert_command(info, out, fmt)
    print("konversi:", " ".join(cmd))
    env = {**os.environ, "HF_HUB_OFFLINE": "1"}  # bobot sudah lokal; jangan unduh ulang
    if subprocess.run(cmd, env=env, check=False).returncode != 0:
        raise SystemExit(f"konversi gagal; cek log optimum-cli di atas ({info.name})")
    return out


# ------------------------------------------------------------- add-local
def _register_body(args: argparse.Namespace, source: str) -> LocalModelRegister:
    return LocalModelRegister(
        source=source,
        alias=args.alias,
        device=args.device,
        tier=args.tier,
        is_enabled=args.enable,
        is_pinned=args.pin,
        supports_tools=False if args.no_tools else None,
        config=json.loads(args.config) if args.config else {},
    )


def _print_detection(info: ArtifactInfo) -> None:
    data = info.to_dict()
    keys = (
        "format",
        "runtime_backend",
        "model_type",
        "tasks",
        "tool_format",
        "context_window",
        "embedding_dimensions",
        "suggested_alias",
        "needs_conversion",
        "convert_task",
        "config",
    )
    print(f"{info.name} ({info.path})")
    for key in keys:
        print(f"  {key:<21} {data[key]}")
    for warning in info.warnings:
        print(f"  ! {warning}")


async def cmd_add_local(args: argparse.Namespace) -> None:
    settings = get_settings()
    try:
        info = inspect_artifact(resolve_source(args.source, local.allowed_roots(settings)))
    except GatewayError as exc:
        raise SystemExit(exc.message) from None
    _print_detection(info)
    if args.dry_run:
        return
    source = args.source
    if info.needs_conversion:
        if not args.convert:
            raise SystemExit("artefak perlu konversi ke IR OpenVINO: ulangi dengan --convert")
        source = str(convert(info, args.weight_format))
    async with SessionLocal() as session:
        try:
            result = await local.register(
                session, Actor(auth=None), _register_body(args, source), settings, None
            )
        except GatewayError as exc:
            raise SystemExit(f"gagal: {exc.message}") from None
    state = "aktif" if result["is_enabled"] else "nonaktif (aktifkan: --enable / PATCH / profil)"
    print(f"terdaftar: {result['alias']} [{state}] vram_mb≈{result['vram_mb']}")
    for warning in result["warnings"]:
        print(f"  ! {warning}")
    print(
        "Gateway & runtime yang sedang berjalan membaca katalog baru setelah restart, atau "
        "daftarkan lewat Admin Console agar langsung di-reload."
    )


# ------------------------------------------------------------- provider remote
def preset_body(args: argparse.Namespace) -> ProviderCreate:
    preset = get_preset(args.preset)
    base_url = args.base_url or preset.base_url
    if preset.requires_base_url and not args.base_url:
        raise SystemExit(f"preset '{preset.code}' butuh --base-url (alamat server)")
    try:
        return ProviderCreate(
            code=args.code or preset.code,
            display_name=args.display_name or preset.display_name,
            adapter=preset.adapter,  # type: ignore[arg-type]
            base_url=base_url,
            api_key_env=args.api_key_env or preset.api_key_env,
            is_enabled=not args.disabled,
            config=dict(preset.config),
        )
    except ValidationError as exc:
        raise SystemExit(f"isian provider tidak valid: {exc}") from None


async def cmd_add_provider(args: argparse.Namespace) -> None:
    body = preset_body(args)
    async with SessionLocal() as session:
        try:
            result = await catalog.create_provider(session, Actor(auth=None), body, None)
        except GatewayError as exc:
            raise SystemExit(f"gagal: {exc.message}") from None
    print(f"provider {result['code']} ({result['config']['adapter']}) → {result['base_url']}")
    if result["api_key_env"]:
        print(f"  isi {result['api_key_env']}=... di .env, lalu: discover-models {result['code']}")


@asynccontextmanager
async def _registry() -> AsyncIterator[ProviderRegistry]:
    registry = ProviderRegistry(get_settings())
    await registry.load()
    try:
        yield registry
    finally:
        await registry.close()


async def cmd_discover_models(args: argparse.Namespace) -> None:
    async with _registry() as registry, SessionLocal() as session:
        try:
            items = await discovery.discover(session, args.provider, registry)
        except GatewayError as exc:
            raise SystemExit(f"gagal: {exc.message}") from None
    items = [i for i in items if any(fnmatchcase(i["id"], p) for p in args.match or ["*"])]
    for item in items:
        state = f"TERDAFTAR {item['registered_as']}" if item["registered_as"] else "BARU"
        caps = [k for k in ("tools", "vision", "json_mode") if item[f"supports_{k}"]]
        kind = item["model_type"] or "dilewati"
        print(f"{state:<40} {kind:<10} {','.join(caps) or '-':<20} {item['id']}")
    print(f"{len(items)} model")


async def cmd_import_models(args: argparse.Namespace) -> None:
    body = ProviderImport(
        match=args.match, tier=args.tier, is_enabled=args.enable, dry_run=args.dry_run
    )
    async with _registry() as registry, SessionLocal() as session:
        try:
            result = await discovery.import_models(
                session, Actor(auth=None), args.provider, body, registry
            )
        except GatewayError as exc:
            raise SystemExit(f"gagal: {exc.message}") from None
    verb = "akan diimpor" if result["dry_run"] else "diimpor"
    for item in result["imported"]:
        print(f"{verb}: {item['alias']}")
    for item in result["skipped"]:
        print(f"dilewati ({item['reason']}): {item['id']}")
    for warning in result["warnings"]:
        print(f"  ! {warning}")


def register_parsers(sub: Any) -> None:
    p = sub.add_parser("scan-local", help="cari artefak model di local_models/ & cache HF")
    p.add_argument("--all", action="store_true", help="tampilkan juga yang sudah terdaftar")
    p.add_argument("-v", "--verbose", action="store_true", help="tampilkan peringatan deteksi")
    p.set_defaults(func=cmd_scan_local)

    p = sub.add_parser("add-local", help="daftarkan model lokal yang sudah ada (deteksi otomatis)")
    p.add_argument("source", help="path folder/file, folder cache HF, atau id repo org/nama")
    p.add_argument("--alias", help="default local/<nama-folder>")
    p.add_argument("--device", choices=("gpu", "npu"), default="gpu")
    p.add_argument("--tier", choices=("light", "heavy"))
    p.add_argument("--enable", action="store_true", help="langsung aktif (default nonaktif)")
    p.add_argument("--pin", action="store_true", help="selalu termuat (cek budget device)")
    p.add_argument("--no-tools", action="store_true", help="paksa tanpa tools (bukan agentic)")
    p.add_argument("--config", help='JSON digabung ke config, mis. {"max_prompt_len": 2048}')
    p.add_argument("--convert", action="store_true", help="konversi safetensors → IR dulu")
    p.add_argument("--weight-format", choices=("int4", "int8", "fp16"))
    p.add_argument("--dry-run", action="store_true", help="tampilkan hasil deteksi saja")
    p.set_defaults(func=cmd_add_local)

    names = [preset.code for preset in PRESETS]
    p = sub.add_parser("add-provider", help="tambah provider remote dari preset")
    p.add_argument("preset", choices=names)
    p.add_argument("--code", help="default = nama preset")
    p.add_argument("--display-name")
    p.add_argument("--base-url", help="wajib untuk preset self-hosted/umum")
    p.add_argument("--api-key-env", help="NAMA env berpola NAMA_API_KEY (nilai di .env)")
    p.add_argument("--disabled", action="store_true")
    p.set_defaults(func=cmd_add_provider)

    p = sub.add_parser("discover-models", help="daftar model dari API provider")
    p.add_argument("provider")
    p.add_argument("--match", nargs="+", help='glob id, mis. "deepseek-*"')
    p.set_defaults(func=cmd_discover_models)

    p = sub.add_parser("import-models", help="impor model provider ke katalog (default nonaktif)")
    p.add_argument("provider")
    p.add_argument("--match", nargs="+", required=True, help='glob id, mis. "deepseek-*" atau "*"')
    p.add_argument("--tier", choices=("light", "heavy"), default="light")
    p.add_argument("--enable", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_import_models)
