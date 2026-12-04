# ADR-005 — Kontrak dan registry adapter

Status **Berlaku**

## Konteks

OpenAI, Anthropic, Gemini, dan runtime memiliki format berbeda.

## Keputusan

Pakai BaseProvider dan skema unified. Pilih adapter melalui registry dan konfigurasi katalog. Simpan nama env pada provider.

## Konsekuensi

Provider kompatibel cukup memakai konfigurasi. Protokol baru memerlukan implementasi dan registrasi.

[Rujukan](../../app/core/registry.py)
