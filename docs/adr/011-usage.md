# ADR-011 — Pencatatan request, attempt, dan biaya

Status **Berlaku**

## Konteks

Fallback dan penggunaan lintas project perlu ditelusuri.

## Keputusan

Simpan request, attempt, agregat usage, tag dan biaya dari tarif katalog. Gunakan mekanisme pemulihan catatan ketika DB gagal.

## Konsekuensi

Akurasi estimasi mengikuti usage upstream dan kualitas tarif katalog.

[Rujukan](../../app/services/usage_service.py)
