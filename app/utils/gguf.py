"""Pembaca metadata header GGUF (tanpa dependensi): hanya key-value skalar & string yang
dikembalikan; array (mis. daftar token) dilewati tanpa dimuat ke memori."""

import struct
from pathlib import Path
from typing import Any, BinaryIO

MAGIC = b"GGUF"
_STRING, _ARRAY = 8, 9
# tipe skalar GGUF → format struct
_SCALARS = {
    0: "B",
    1: "b",
    2: "H",
    3: "h",
    4: "I",
    5: "i",
    6: "f",
    7: "?",
    10: "Q",
    11: "q",
    12: "d",
}
MAX_STRING = 1 << 20  # string metadata > 1 MiB = file rusak / bukan GGUF


class GGUFError(ValueError):
    """File bukan GGUF atau header rusak."""


def _read(fh: BinaryIO, fmt: str) -> Any:
    size = struct.calcsize("<" + fmt)
    raw = fh.read(size)
    if len(raw) != size:
        raise GGUFError("header GGUF terpotong")
    return struct.unpack("<" + fmt, raw)[0]


def _string(fh: BinaryIO) -> str:
    length = _read(fh, "Q")
    if length > MAX_STRING:
        raise GGUFError("string metadata GGUF terlalu panjang")
    return fh.read(length).decode("utf-8", errors="replace")


def _skip_array(fh: BinaryIO) -> None:
    item_type, count = _read(fh, "I"), _read(fh, "Q")
    if item_type == _STRING:
        for _ in range(count):
            fh.seek(_read(fh, "Q"), 1)
    elif item_type in _SCALARS:
        fh.seek(struct.calcsize("<" + _SCALARS[item_type]) * count, 1)
    else:
        raise GGUFError(f"tipe array GGUF tidak didukung: {item_type}")


def read_metadata(path: Path) -> dict[str, Any]:
    with path.open("rb") as fh:
        if fh.read(4) != MAGIC:
            raise GGUFError(f"{path.name} bukan file GGUF")
        version = _read(fh, "I")
        if version < 2:
            raise GGUFError(f"GGUF versi {version} tidak didukung")
        _read(fh, "Q")  # jumlah tensor
        out: dict[str, Any] = {}
        for _ in range(_read(fh, "Q")):
            key, kind = _string(fh), _read(fh, "I")
            if kind == _STRING:
                out[key] = _string(fh)
            elif kind == _ARRAY:
                _skip_array(fh)
            elif kind in _SCALARS:
                out[key] = _read(fh, _SCALARS[kind])
            else:
                raise GGUFError(f"tipe metadata GGUF tidak dikenal: {kind}")
    return out
