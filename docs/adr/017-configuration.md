# ADR-017 — Konfigurasi env dan rahasia

Status **Berlaku**

## Konteks

Deployment dan provider memiliki secret serta konfigurasi berbeda.

## Keputusan

Gunakan konfigurasi tervalidasi dari env. Batasi referensi key provider remote ke nama berpola *_API_KEY dan kelola profil lewat CLI.

## Konsekuensi

Perubahan env memerlukan restart proses yang membacanya.

[Rujukan](../../app/core/config.py)
