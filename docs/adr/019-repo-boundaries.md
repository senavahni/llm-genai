# ADR-019 — Kepemilikan dan rilis tiap repo

Status **Usulan**

## Konteks

Gateway, MCP dan Marketing Dashboard perlu berdiri sendiri sambil tetap bisa berintegrasi.

## Keputusan

Gateway memiliki API inferensi dan data gateway. Gunakan kontrak HTTP yang dipublikasikan antarrepositori, dengan konfigurasi dan provisioning konsumen di repo pemilik. Validasi gateway dengan klien generik. Validasi kompatibilitas lintas repo dijalankan terpisah.

## Konsekuensi

Build, test dan rilis dapat berjalan mandiri setelah pekerjaan MIG-01–03 selesai. Batas kepemilikan MCP/Dashboard perlu ditinjau pada repo masing-masing.

[Rujukan](../TASKS.md)
