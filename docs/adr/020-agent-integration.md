# ADR-020 — Integrasi agent lokal dan berbasis API

Status **Usulan**

## Konteks

Agent bisa berupa klien inferensi atau layanan yang menjalankan workflow sendiri.

## Keputusan

Gunakan project/key serta route untuk kedua jalur inferensi. Agent memiliki prompt, memori, tools dan orkestrasi. API inferensi dengan protokol baru memakai adapter provider. Layanan agent dengan kontrak seperti run/status/cancel perlu evaluasi integrasi sendiri di aplikasi pemilik workflow.

## Konsekuensi

Adapter inferensi tetap sederhana dan kemampuan khas agent dapat dipertahankan. Uji dengan klien generik pada satu jalur lokal dan satu jalur API.

[Rujukan](../MVC.md)
