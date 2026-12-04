# ADR-006 — Proses inferensi lokal

Status **Berlaku**

## Konteks

Inferensi lokal perlu lifecycle yang berbeda dari proses HTTP publik.

## Keputusan

Jalankan runtime terpisah pada loopback dengan token internal dan gunakan OpenVINO pada GPU/NPU.

## Konsekuensi

Gateway dapat beroperasi dalam profil remote-only. Kesehatan route lokal bergantung pada runtime.

[Rujukan](../deployment.md)
