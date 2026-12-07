# Catatan pekerjaan operasional

Daftar prioritas dan status rilis ada di [TASKS](TASKS.md). Lihat [katalog](model-catalog.md#profil-operasional) untuk profil aktif yang tercatat.

## Perlu tindakan pemilik proyek

- ~~**Isi minimal satu API key** di `.env`~~ — selesai: `OPENAI_API_KEY` dan `OPENROUTER_API_KEY`
  terisi; harga model remote ada di seed. Provider baru bisa ditambah lewat preset
  (`manage.py add-provider`, lihat `docs/model-catalog.md`).
- **RAM**: model lokal 7B butuh RAM bebas ±6 GB setelah warmup (`docs/perf-report.md`). Setelah
  upgrade RAM: `manage.py apply-profile full` → `start-all.bat` → `test-hardware.bat`.

## Pekerjaan lanjutan

- Coder-1.5B: hint `tool_followup_hint` per model di runtime (disetujui, "pilihan 2") agar tidak
  mengulang tool call setelah menerima hasil tool; diperlukan saat profil `ram16` dipakai dengan MCP.
- Uji Traefik (Mode B): streaming real-time, 403 `/admin` dari luar allowlist, `client_ip` asli.
- Jalankan contoh `examples/` terhadap gateway (butuh API key remote atau profil `ram16`).
- Live smoke test provider remote (`tests/live`) setelah key diisi.
- Throughput > 80 RPS: write-behind batch untuk finalisasi usage (`docs/perf-report.md`).
- Uji swap 100× ulang setelah RAM cukup.
