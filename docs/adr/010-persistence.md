# ADR-010 — PostgreSQL, migrasi, dan katalog

Status **Berlaku**

## Konteks

Konfigurasi, usage dan audit perlu bertahan setelah restart.

## Keputusan

Gunakan PostgreSQL dan SQLAlchemy, migrasi Alembic, seed katalog awal, serta snapshot katalog di proses gateway.

## Konsekuensi

Operator perlu menjaga DB dan urutan migrasi. Mutasi katalog admin memicu reload.

[Rujukan](../database.md)
