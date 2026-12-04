# ADR-007 — Budget perangkat dan profil

Status **Berlaku**

## Konteks

Model lokal berbagi RAM sistem dan kapasitas perangkat terbatas.

## Keputusan

Kelola reservasi, pin, antrean dan eviksi. Profil mengatur model aktif dan whitelist runtime.

## Konsekuensi

Pemindaian dan pemuatan model dapat dibatasi. Pergantian model dapat menambah latensi.

[Rujukan](../../runtime/device/manager.py)
