# PRD — LLM Gateway

## Tujuan

Sediakan satu API inferensi yang kompatibel OpenAI untuk aplikasi dan agent. Operator mengelola provider, model, route, izin dan biaya dari gateway. Pengguna klien dapat mengganti model melalui alias yang stabil.

## Pengguna dan kebutuhan

| Pengguna | Kebutuhan |
|---|---|
| Pengembang atau agent | Satu base URL, key per kebutuhan akses, daftar model, streaming, tool calling, embedding, dan pesan kesalahan konsisten |
| Operator | Mengaktifkan provider dan model, mengubah route, membatasi pemakaian, memantau kesehatan, dan mengaudit biaya |
| Pengguna model lokal | Menjalankan inferensi OpenVINO di GPU/NPU sesuai profil dan kapasitas mesin |

## Batas produk

Gateway memiliki API inferensi, katalog, seleksi model, akses, usage dan runtime lokal. Aplikasi pemanggil memiliki prompt, memori percakapan, eksekusi tools dan orkestrasi agent. Tool call dari model dikembalikan kepada pemanggil.

Target pengembangan adalah tiga repo dengan siklus build, test, deployment, dan rilis mandiri. MCP dan Marketing Dashboard dapat mengintegrasikan kontrak yang dipublikasikan. Pembagian kepemilikan pada repo lain perlu disepakati masing-masing. Lihat [ADR-019](adr/019-repo-boundaries.md).

## Kriteria keberhasilan

- Gateway dapat dipasang, dijalankan, dan diuji sendiri dengan klien generik.
- Provider kompatibel dapat ditambah lewat katalog. Protokol upstream baru memiliki jalur adapter yang terdokumentasi dan dapat diuji.
- Agent dengan inferensi lokal maupun remote dapat memakai kontrak klien yang sama.
- Operator dapat memeriksa model terpilih, status provider, estimasi biaya, dan batas project.

Lihat [SRS](SRS.md), [MVC](MVC.md), dan [TASKS](TASKS.md).
