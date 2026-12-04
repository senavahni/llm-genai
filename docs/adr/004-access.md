# ADR-004 — Project, scope, dan key

Status **Berlaku**

## Konteks

Aplikasi dan operator membutuhkan izin berbeda.

## Keputusan

Simpan verifikasi key dengan HMAC dan pepper. Pisahkan scope admin/klien. Terapkan allowlist project dengan opsi override per key.

## Konsekuensi

Rotasi dan pembatasan satu aplikasi dapat dilakukan secara terpisah.

[Rujukan](../admin-api.http)
