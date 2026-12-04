# ADR-016 — Deployment portable dan proxy opsional

Status **Berlaku**

## Konteks

Gateway harus dapat berjalan di Windows tanpa Docker.

## Keputusan

Gunakan skrip portable, PostgreSQL dan profil operasional. Sediakan Mode A langsung atau Mode B dengan Traefik.

## Konsekuensi

Mode B memerlukan verifikasi streaming, IP klien dan aturan akses admin.

[Rujukan](../deployment.md)
