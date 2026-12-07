# Kontrak publik Gateway (MIG-03)

Kontrak ini berlaku untuk semua aplikasi klien. Klien bergantung hanya pada isi dokumen ini,
tidak pada nama project, route, atau model tertentu di instalasi lain. Perubahan yang merusak
kontrak memerlukan versi mayor (SemVer) dan masa kompatibilitas.

## Koneksi

| Item | Nilai |
|---|---|
| Base URL | `http://<host>:<APP_PORT>/v1` (default `http://127.0.0.1:8000/v1`) |
| Auth | `Authorization: Bearer lgw_…`, satu key milik satu project |
| Format | API OpenAI. SDK resmi `openai` (Python/JS) didukung dan diuji |

## Endpoint klien

| Endpoint | Scope key | Catatan |
|---|---|---|
| `POST /chat/completions` | `chat` | stream SSE, `stream_options.include_usage`, tools, `response_format` |
| `POST /completions` | `completions` | termasuk FIM (`suffix`) |
| `POST /embeddings` | `embeddings` | `encoding_format` float/base64, `dimensions` bila model mendukung |
| `POST /rerank` | `embeddings` | ekstensi: `{model, query, documents[], top_n?, return_documents?}` → `{object, model, results[{index, relevance_score, document?}], usage}` |
| `POST /images/generations`, `POST /images/edits` | `images` | `GET /images/files/{id}` untuk `response_format=url` |
| `GET /models`, `GET /models/{id}` | `models:read` | hanya model/route yang diizinkan untuk key |
| `GET /usage` | `usage:read` | pemakaian project sendiri |

Field opsional khusus gateway dikirim lewat `provider_options` di body (SDK: `extra_body`),
mis. `{"provider_options": {"input_type": "query", "truncate": true}}`.

## Objek model (`GET /models`)

Field standar OpenAI (`id`, `object`, `owned_by`) plus ekstensi:

| Field | Arti |
|---|---|
| `x_type` | `chat` · `completion` · `embedding` · `rerank` · `image` |
| `x_tasks` | daftar tugas seragam lokal & remote: `chat`, `completion`, `embedding`, `rerank`, `text-to-image`, `image-to-image`, `vision`, `tools` (agentic), `json` |
| `x_capabilities` | flag boolean ringkas (`tools`, `vision`, `json`, `fim`, `image`, `image_edit`, `embedding`, `rerank`) |
| `x_device`, `x_tier`, `x_pricing` | device pelayan, tier, estimasi harga |
| `x_targets` (route) | kandidat route berurutan |

Pilih model berdasarkan `x_tasks`, bukan dari pola nama. Contoh: model agentic adalah yang
`x_tasks` berisi `tools`.

## Header

| Arah | Header | Arti |
|---|---|---|
| request | `X-Request-ID` | id korelasi (dibuat gateway bila kosong) |
| request | `X-Priority: interactive\|bulk` | antrean prioritas embedding lokal |
| request | `X-Request-Tags: job=…,stage=…` | maks. 5 pasang, untuk laporan usage |
| respons | `X-Gateway-Model`, `X-Gateway-Provider`, `X-Gateway-Device`, `X-Gateway-Attempts` | siapa yang melayani |
| respons | `X-Gateway-Warning` | mis. `input_truncated:N`, `quota_80pct:…` |
| respons | `X-RateLimit-*` | sisa kuota rpm/tpm key |

## Error

Format OpenAI: `{"error": {"message", "type", "code", "param", "request_id"}}`. Status yang
dipakai klien: 400 (request/kapabilitas, termasuk `input_too_long`), 401 (key), 403
(`model_not_allowed` / scope), 404 (model/route tidak ada), 413 (payload terlalu besar), 429 (rate limit/kuota, ada `Retry-After`),
502/503/504 (upstream/runtime). Retry hanya untuk 429 dan 5xx.

## Izin model

Pola project (dan pola khusus key, bila ada) harus mencakup **alias route dan model targetnya**,
mis. `["smart", "anthropic/*"]`. Route tanpa target yang diizinkan → 403 `model_not_allowed`.

## Provisioning (Admin API, admin key)

Aplikasi yang memprovision key sendiri cukup memakai `POST /admin/projects`,
`POST /admin/projects/{id}/keys`, `PUT /admin/projects/{id}/allowed-models`, dan
`/admin/projects/{id}/quotas`. Slug project ditentukan oleh **konfigurasi aplikasi**, bukan oleh
gateway. Key hanya tampil sekali di respons pembuatan atau rotasi.
