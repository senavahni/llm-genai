# ADR-012 — Rate limit dan kuota project

Status **Berlaku**

## Konteks

Beban dan biaya perlu dibatasi per konsumen.

## Keputusan

Gunakan pembatas RPM/TPM per key dan kuota project. Gateway berjalan satu worker untuk state pembatas yang in-memory.

## Konsekuensi

Migrasi multi-worker memerlukan desain state bersama.

[Rujukan](../../app/services/quota_service.py)
