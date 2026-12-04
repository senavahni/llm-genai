# SRS — LLM Gateway

Persyaratan berikut mendokumentasikan baseline gateway. Verifikasi berbasis suite yang tersedia dan prosedur operasional. Status eksekusi ada di [TASKS](TASKS.md).

| ID | Persyaratan | Verifikasi | ADR |
|---|---|---|---|
| SRS-01 | Sediakan `/v1/models`, chat/completions, completions, embeddings, images generations/edits, serta usage sesuai izin dan kemampuan model. Pertahankan format OpenAI untuk kontrak publik. | Suite contract dan integrasi API v1 | [02](adr/002-public-api.md) |
| SRS-02 | Autentikasi bearer key gateway, batasi scope admin/klien, dan terapkan pola model project atau override per key. Untuk virtual route, route serta model kandidat harus diizinkan. | Integrasi auth/admin | [04](adr/004-access.md) |
| SRS-03 | Pilih kandidat aktif yang berizin dan sesuai kapabilitas. Terapkan kebijakan fallback dan circuit breaker. Streaming SSE hanya boleh berpindah kandidat sebelum output pertama. | Unit router/stream dan integrasi API | [03](adr/003-routing.md) |
| SRS-04 | Muat provider, model dan route dari katalog DB. Gunakan adapter sesuai format upstream. Ambil kredensial remote dari env provider. | Unit adapter dan integrasi custom provider | [05](adr/005-provider-adapters.md) |
| SRS-05 | Jalankan inferensi lokal lewat proses OpenVINO dengan autentikasi internal, model whitelist dan budget perangkat. GPU/NPU adalah target operasional. | Unit runtime dan smoke GPU/NPU | [06](adr/006-local-runtime.md), [07](adr/007-device-management.md), [08](adr/008-local-backends.md) |
| SRS-06 | Pertahankan urutan hasil batch embedding. Terapkan batas input dan batch, dimensi sesuai model, serta prioritas interactive/bulk. `embed-local` memakai ruang vektor lokal tersendiri. | Unit embedding, integrasi runtime, benchmark GPU | [09](adr/009-embeddings.md) |
| SRS-07 | Catat request, percobaan upstream, usage, estimasi biaya dan tag. Batasi RPM/TPM serta kuota project, termasuk biaya sesuai konfigurasi. | Integrasi usage/kuota dan load test | [11](adr/011-usage.md), [12](adr/012-quotas.md) |
| SRS-08 | Sediakan pengelolaan project, key, provider, model, route dan audit melalui Admin API. Batasi akses UI konsol ke loopback. | Integrasi Admin API dan pemeriksaan konsol | [13](adr/013-admin.md) |
| SRS-09 | Kelola skema PostgreSQL lewat Alembic dan konfigurasi deployment lewat env serta profil. Sediakan health, metrics, log dengan redaksi secret, retensi, backup dan verifikasi restore. | Migrasi DB kosong/uji, integrasi health dan maintenance, smoke deployment | [10](adr/010-persistence.md), [14](adr/014-observability.md), [15](adr/015-maintenance.md), [16](adr/016-deployment.md) |

## Persyaratan migrasi

| ID | Persyaratan | Verifikasi |
|---|---|---|
| SRS-M01 | Gateway dapat di-setup dan diuji tanpa checkout, database, atau service MCP dan Marketing Dashboard. Konfigurasi konsumen berada di luar inti gateway. | Fresh checkout beserta PostgreSQL dan fixture gateway, lalu contract test memakai klien generik |
| SRS-M02 | Protokol upstream baru dapat diuji dengan kontrak adapter. URL, alias, izin, format error, SSE dan pencatatan klien lama tetap kompatibel selama migrasi. | Contract suite adapter baru dan regresi adapter lama |
| SRS-M03 | Jalur model lokal dan model remote tersedia untuk agent melalui konfigurasi project. Agent yang menjalankan workflow dievaluasi sebagai integrasi terpisah. | Smoke dua jalur dengan satu klien generik dan kredensial per project |

Rujukan implementasi operasional ada di [katalog](model-catalog.md), [integrasi klien](client-integration.md), [deployment](deployment.md), dan [database](database.md).
