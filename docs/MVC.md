# MVC dan batas modul

Gateway menggunakan layering MVC untuk HTTP API. Route menerima permintaan, controller menjalankan konversi dan orkestrasi entry point, service menangani aturan aplikasi, dan model ORM menyimpan state. Respons JSON/SSE dibentuk pada batas API. Admin Console memakai API admin.

| Modul | Peran |
|---|---|
| [app/routes](../app/routes), [app/controllers](../app/controllers), [app/schemas](../app/schemas) | Entrypoint, validasi, konversi OpenAI ↔ skema internal, respons publik/admin |
| [app/services](../app/services) | Akses, routing, fallback, inferensi, usage, kuota, audit, maintenance |
| [app/services/providers](../app/services/providers), [registry](../app/core/registry.py) | Normalisasi protokol upstream dan pemuatan katalog |
| [app/models](../app/models), [migrations](../migrations) | Model ORM dan evolusi skema PostgreSQL |
| [runtime](../runtime) | API internal, katalog lokal, backend OpenVINO, pengelolaan perangkat |
| [scripts](../scripts), [deploy](../deploy), [tests](../tests) | Provisioning, deployment, verifikasi kontrak dan hardware |

```text
Aplikasi atau agent → Gateway /v1 → autentikasi/izin/kuota → router
  → adapter remote → API upstream
  → adapter runtime → backend OpenVINO di GPU/NPU
Gateway → usage, attempt dan audit → PostgreSQL
Operator → Admin Console atau Admin API → katalog dan kebijakan
```

## Titik ekstensi

| Kasus | Jalur |
|---|---|
| Model atau provider kompatibel | Daftarkan provider bila perlu, lalu model, kapabilitas, route dan izin. |
| Format inferensi remote baru | Implementasikan kontrak [BaseProvider](../app/services/providers/base.py), daftar di registry, uji normalisasi request/response, streaming, error dan usage sesuai kapabilitas. Perubahan registrasi juga harus mencakup validasi adapter admin. |
| Model lokal pada backend yang ada | Daftarkan artefak, perangkat, estimasi memori dan profil. |
| Format runtime lokal baru | Tambahkan implementasi backend dan kaitkan dengan katalog/runtime. Pertahankan kontrak HTTP internal selama memungkinkan. |
| Agent lokal atau agent yang memakai API | Jalankan orkestrasi di aplikasi yang memiliki workflow. Konfigurasikan endpoint gateway, route dan key. Jika layanan agent hanya menawarkan eksekusi workflow, evaluasi kontraknya terpisah sesuai [ADR-020](adr/020-agent-integration.md). |

Lihat [ADR layering](adr/001-layering.md) dan [SRS](SRS.md).
