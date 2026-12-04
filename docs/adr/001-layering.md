# ADR-001 — Layering HTTP, service, dan data

Status **Berlaku**

## Konteks

API publik dan admin berbagi aturan aplikasi.

## Keputusan

Gunakan route → controller → service; ORM untuk persistensi dan skema unified untuk data inferensi.

## Konsekuensi

Perubahan transport dapat diuji tanpa memindahkan aturan routing ke handler.

[Rujukan](../MVC.md)
