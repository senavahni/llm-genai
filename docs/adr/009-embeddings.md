# ADR-009 — Embedding lokal dan batch

Status **Berlaku**

## Konteks

Embedding volume besar berbagi GPU dengan permintaan interaktif.

## Keputusan

Gunakan Qwen3-Embedding lokal melalui embed-local. Batasi batch dan panjang input, lalu jadwalkan interactive/bulk per batch. Pertahankan ruang vektor route.

## Konsekuensi

Penggantian model embedding perlu memperhitungkan dimensi dan reindex data.

[Rujukan](../../runtime/backends/ov_embed_backend.py)
