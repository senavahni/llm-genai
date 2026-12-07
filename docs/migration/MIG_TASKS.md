# MIG-01–03 — Gateway mandiri & adapter dinamis

Status dan prioritas ada di [TASKS](../TASKS.md). Batas repo mengikuti [ADR-019](../adr/019-repo-boundaries.md).

## Tujuan

1. Model lokal yang **sudah ada di disk** (format apa pun) bisa didaftarkan dengan satu perintah,
   tanpa menulis ulang field katalog atau mengedit skrip konversi.
2. Model dari provider lain bisa ditambahkan dari preset atau daftar `/models` provider.
3. Satu cara mendeklarasikan kapabilitas model, sama untuk lokal dan remote:
   `chat`, `completion` (text-to-text/FIM), `embedding`, `rerank`, `text-to-image`,
   `image-to-image`, `vision`, `tools` (agentic), `json`.

## Keputusan (7 Des 2026)

| Topik | Keputusan |
|---|---|
| Engine lokal | Tetap **OpenVINO saja** di GPU/NPU (DoD: tanpa CPU, tanpa Ollama). Format lain dikonversi atau dibaca OpenVINO. |
| Format | IR OpenVINO → langsung. Safetensors/HF cache → konversi otomatis `optimum-cli` (opsional, `--convert`). GGUF → `LLMPipeline` OpenVINO GenAI (eksperimental, arsitektur terbatas). ONNX/lainnya → ditolak dengan pesan jelas. |
| Antarmuka | CLI (`manage.py`) + Admin API + halaman Admin Console. |
| Lintas repo | Pekerjaan hanya di repo gateway. MIG-03 = kontrak + panduan migrasi untuk repo MCP/Dashboard. |
| Rerank | Ditambahkan: backend `openvino_rerank` (`TextRerankPipeline`) + `POST /v1/rerank`. |

## Rancangan MIG-02

### Kapabilitas
- `model_type` bertambah `rerank`; `runtime_backend` bertambah `openvino_rerank`; endpoint
  `rerank` & scope `rerank` (migrasi `0007`).
- `ModelConfig.tasks` (turunan, tanpa kolom baru) menyatukan `model_type`, `supports_*` dan
  `config.tasks` → dipakai `/v1/models`, Admin API, konsol.

### Model lokal
- `runtime/core/inspect.py` (tanpa import openvino): folder/file/HF-cache → `ArtifactInfo`
  (format, backend, model_type, kapabilitas, context, dimensi embedding, alias usulan,
  perlu konversi?, peringatan). Aturan deteksi: `model_index.json` → diffusion; IR
  `openvino_language_model.xml` + vision → VLM; `openvino_model.xml` → LLM/embedding/rerank
  dari `config.json`, nama & berkas sentence-transformers; `*.gguf` → LLM; safetensors → konversi.
- `app/services/local_model_service.py`: scan folder `local_models/` + HF cache (hanya akar yang
  diizinkan, anti path traversal), inspect, register (sha256 + `create_model` yang sudah ada).
- CLI: `manage.py scan-local`, `manage.py add-local <path|org/repo> [--alias --device --enable
  --pin --convert --weight-format --dry-run]`.
- Admin API: `GET /admin/local-models`, `POST /admin/local-models/inspect`,
  `POST /admin/local-models/register`.

### Provider
- Preset provider (`app/services/providers/presets.py`): DeepSeek, Groq, OpenRouter, Mistral,
  Together, Fireworks, xAI, vLLM/LM Studio LAN, dll. → `adapter`, `base_url`, `api_key_env`.
- Discovery: `BaseProvider.list_models()` (OpenAI `/models`, Anthropic `/v1/models`,
  Gemini `models`) → impor sebagai model nonaktif `<code>/<nama>`.
- CLI: `manage.py add-provider <preset|code>`, `manage.py import-models <provider> [--match]`.
- Admin API: `GET /admin/provider-presets`, `GET /admin/providers/{code}/discover`,
  `POST /admin/providers/{code}/import`.

### Opsi adapter
- Skema `AdapterOptions` tervalidasi untuk `providers.config`/`models.config` (adapter, auth,
  headers, `max_tokens_param`, `drop_params`, `extra_body`) → kesalahan konfigurasi ditolak saat
  disimpan, bukan saat request.

## Urutan kerja

| # | Pekerjaan | Verifikasi | Status |
|---|---|---|---|
| 1 | MIG-01: test tidak bergantung `.env` lokal | suite lulus dengan/ tanpa key di `.env` | selesai |
| 2 | Inspector artefak lokal | unit test per format (fixture folder palsu) | selesai |
| 3 | Registrasi lokal: service + CLI + Admin API | integration test; 3 model di disk terdaftar | selesai |
| 4 | Rerank end-to-end (migrasi, backend, runtime, provider, `/v1/rerank`) | unit + integration (backend palsu) + hardware `-m gpu` | selesai (smoke GPU manual) |
| 5 | Preset & discovery provider + CLI/API | unit (mock HTTP) + integration | selesai |
| 6 | `AdapterOptions` + `tasks` | unit + regresi adapter | selesai |
| 7 | Admin Console: halaman Model (scan/daftar lokal, preset, impor) | test console | selesai |
| 8 | MIG-01: lepas wiring konsumen (MCP hardcode di konsol, dll.) + smoke klien generik | smoke OpenAI SDK | selesai |
| 9 | MIG-03: kontrak publik + panduan migrasi konsumen | review dokumen | selesai: [kontrak](public-contract.md) · [panduan](consumer-guide.md) |

## Tindak lanjut
- ~~Uji kesetaraan skor Qwen3-Reranker (OpenVINO GenAI vs referensi HF).~~ Selesai 7 Des 2026:
  `TextRerankPipeline` mengabaikan `chat_template.jinja`, jadi skor sebelumnya hampir acak. Backend
  kini merakit prompt (`query_template`/`document_template`). Seed beralih ke INT8 karena praktis
  identik dengan FP32 (detail: [hardware.md](../hardware.md#kesetaraan-rerank-lokal--qwen3-reranker-06b-7-desember-2026)).
- DB dev yang sudah memuat `local/qwen3-reranker-0.6b` perlu `manage.py seed --update-local`
  (atau edit config model di konsol) agar template prompt reranker terpasang.
- Format tool `xml_function` (LFM) belum didukung, jadi model seperti itu terdaftar tanpa tools.
- DB dev perlu `manage.py seed` (keputusan operator) agar entri katalog terbaru masuk.
- Migrasi di repo MCP/Dashboard sesuai [panduan konsumen](consumer-guide.md).
