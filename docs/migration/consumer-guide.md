# Panduan migrasi konsumen (MIG-01 / MIG-03)

Untuk repo MCP dan Dashboard. Pekerjaan di repo masing-masing. Gateway tidak lagi memuat wiring
khusus konsumen, dan semua perubahan di sisi gateway bersifat aditif: tidak ada endpoint atau
field yang dihapus.

## Inventaris (MIG-01)

| Tempat | Sebelumnya | Sekarang |
|---|---|---|
| Admin Console | hardcode project `marketing-mcp`, teks & checklist khusus MCP | checklist generik per project aktif. Teks merujuk "aplikasi klien" |
| `env_status` (keterangan `APP_PORT`) | menyebut `LLM_GATEWAY_URL` MCP | base URL `/v1` generik |
| Test gateway | bergantung key di `.env` lokal | env eksplisit menang atas `.env`. Suite lulus tanpa repo lain |
| `scripts/bench_embed.py` | membaca eval KB di `../mcp/tests/eval/kb` | tetap (benchmark dev opsional, bukan bagian setup/test) |
| `app/console/kit.js` | salinan identik di repo MCP | tetap. Sinkronkan manual bila diubah |

Smoke klien generik: `tests/integration/test_generic_client_smoke.py`. Alurnya: provisioning
lewat Admin API, lalu SDK `openai` memanggil models, chat, stream, embeddings, dan memastikan
izin ditolak.

## Langkah per konsumen

1. **Konfigurasi**: pakai `base_url` + key `lgw_` saja (lihat
   [kontrak publik](public-contract.md)). Simpan slug project di konfigurasi aplikasi. MCP:
   jadikan `marketing-mcp` nilai default konfigurasi, bukan asumsi di gateway.
2. **Pemilihan model**: ganti heuristik nama model dengan `x_tasks` / `x_type` dari
   `GET /v1/models`. Contoh: agentic = `tools`, retrieval = `embedding`/`rerank`.
3. **Izin**: pastikan pola project mencakup route **dan** target (`smart` + `anthropic/*`).
4. **Opsional**: pakai `POST /v1/rerank` (scope `embeddings`, key lama sudah bisa) untuk
   pengurutan ulang hasil retrieval.
5. **Smoke di repo konsumen**: jalankan alur utama terhadap gateway versi baru dengan key
   project konsumen.
6. **Hapus wiring lama** setelah masa kompatibilitas (satu rilis minor), sesuai ADR-019.

## Pemulihan selama transisi

- Konfigurasi konsumen lama tetap jalan: nama project, route, dan format respons tidak berubah.
- Migrasi DB `0007_rerank` dapat di-downgrade (`alembic downgrade 0006`). Request rerank di log
  dipetakan ke `embeddings` dan model rerank di-retire.
- Konsol lama dapat dipulihkan dari tag rilis sebelumnya. Konsol baru tidak menyimpan state.
