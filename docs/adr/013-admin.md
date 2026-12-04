# ADR-013 — Admin API, konsol, dan audit

Status **Berlaku**

## Konteks

Operator perlu mengelola akses, katalog dan runtime.

## Keputusan

Kelola perubahan melalui Admin API dan audit. Batasi konsol ke loopback dan gunakan admin key.

## Konsekuensi

Perubahan konfigurasi dapat ditelusuri. Kredensial upstream dikelola melalui env.

[Rujukan](../admin-api.http)
