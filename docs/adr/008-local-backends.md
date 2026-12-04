# ADR-008 — Backend teks, FIM, vision, dan gambar

Status **Berlaku**

## Konteks

Kebutuhan inferensi lokal memerlukan pipeline yang berbeda.

## Keputusan

Pilih backend OpenVINO sesuai model. Gunakan pipeline LLM untuk teks/FIM, VLM untuk vision, dan diffusion untuk gambar serta edit.

## Konsekuensi

Setiap artefak perlu divalidasi dengan kapabilitas, parameter, dan memori perangkatnya.

[Rujukan](../../runtime/backends)
