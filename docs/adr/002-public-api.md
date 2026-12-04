# ADR-002 — API OpenAI-compatible

Status **Berlaku**

## Konteks

Klien menggunakan SDK dan alat dengan base URL yang dapat dikonfigurasi.

## Keputusan

Gunakan endpoint /v1, format OpenAI, SSE, dan header metadata gateway.

## Konsekuensi

Ekstensi provider tetap perlu dinormalisasi ke format publik.

[Rujukan](../client-integration.md)
