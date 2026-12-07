# TASKS — LLM Gateway

## Status

- **Rilis 0.1.0** mencatat TASK-01–23 selesai. [Arsip task](archive/prd-v2/tasks/README.md)
- **LGW-V1-01–06** tercatat di bagian Unreleased. Checklist rilis dan bukti verifikasi lengkap masih perlu ditutup pada **LGW-V1-07**. [Changelog](../CHANGELOG.md) · [Rancangan teknis dan checklist awal](v1.0.0/V1_TASKS.md#lgw-v1-07--testing-dokumentasi-rilis-v100)
- **Operasional** mencakup validasi kredensial dan harga provider, contoh klien, live test, Traefik Mode B, hint tool Coder-1.5B, tes swap setelah upgrade RAM, dan optimasi batching usage jika target melebihi 80 RPS. [Catatan operasional](todo.md)

## Rencana migrasi

| Urutan | Pekerjaan | Selesai ketika |
|---|---|---|
| MIG-01 · Baseline mandiri | Inventaris integrasi MCP/Dashboard dan pisahkan konfigurasi serta provisioning khusus konsumen. Rekam perilaku API dan buat smoke test klien generik. | Fresh checkout gateway lulus setup dan uji kontrak tanpa dua repo lain. |
| MIG-02 · Kontrak adapter | Rapikan registrasi provider secara bertahap. Uji satu adapter API baru dan satu jalur runtime lokal dari antarmuka klien yang sama. | Adapter baru dan lama lulus regresi untuk izin, alias, error, streaming dan usage yang relevan. |
| MIG-03 · Migrasi konsumen | Pindahkan integrasi satu per satu ke konfigurasi kontrak publik, lakukan smoke masing-masing, lalu hapus wiring lama setelah masa kompatibilitas. | Kedua konsumen lolos uji masing-masing dan konfigurasi sebelumnya masih bisa dipulihkan selama transisi. |

Progres di sisi gateway: [MIG_TASKS](migration/MIG_TASKS.md).
- MIG-01 selesai di gateway: konsol generik dan smoke klien generik.
- MIG-02 selesai: registrasi model lokal dan provider, rerank, serta opsi adapter.
- MIG-03 sisi gateway selesai: [kontrak publik](migration/public-contract.md) dan [panduan konsumen](migration/consumer-guide.md). Migrasi tiap konsumen dikerjakan di repo masing-masing.

Pada penutupan LGW-V1-07, verifikasi unit/integrasi, smoke GPU embedding dan secret scan, sinkronkan docs/config, lalu siapkan versi dan tag rilis. E2E MCP/Dashboard dicatat sebagai hasil kompatibilitas terpisah dalam target migrasi. Perubahan syarat rilis lintas repo mengikuti [ADR-019](adr/019-repo-boundaries.md).
