# ADR-014 — Status, metrics, dan log

Status **Berlaku**

## Konteks

Operator perlu membedakan proses hidup dari layanan siap.

## Keputusan

Pisahkan health/live dan health/ready, sediakan metrics dan log terstruktur dengan request ID serta redaksi secret.

## Konsekuensi

Kesiapan bergantung pada provider/runtime yang relevan dengan route.

[Rujukan](../operations.md)
