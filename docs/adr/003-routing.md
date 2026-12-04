# ADR-003 — Alias, kapabilitas, dan fallback

Status **Berlaku**

## Konteks

Satu route dapat memakai beberapa model dengan fitur dan kesehatan berbeda.

## Keputusan

Filter akses dan kapabilitas, terapkan urutan route serta circuit breaker. Batasi fallback SSE sebelum output pertama.

## Konsekuensi

Admin dapat memperbarui kandidat tanpa mengubah alias klien. Gangguan setelah output pertama tetap terlihat oleh klien.

[Rujukan](../../app/services/router_service.py)
