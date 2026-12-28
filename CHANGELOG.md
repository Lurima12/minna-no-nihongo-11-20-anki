# Changelog

All notable changes to this project are documented here. Format follows Keep a Changelog; content stages use dated labels (UTC+7).

## [1.0.2] - 2026-12-28

### Diubah
- Simbol bintang (★) dihapus: varian `Bun no Bunpou 2 ★` → `Bun no Bunpou 2`; rumpang target soal Bun no Bunpou 2 ditandai kotak `？`, pembahasan `？ = <jawaban>`. Jumlah tetap 1.266 catatan · 1.839 kartu.

## [1.0.1] - 2026-12-28

### Diubah
- Penyelarasan istilah di seluruh deck: **Bunpo → Bunpou** (subdeck `Latihan::Bunpou`, chip `Latihan Bunpou`, tag `latihan-bunpou`) dan varian JLPT **Bunpou 2 → Bun no Bunpou 2**. Jumlah dan isi kartu tidak berubah (1.266 catatan · 1.839 kartu).

## [1.0.0] - 2026-12-28

Rilis pertama — **Minna no Nihongo I (Pelajaran 11–20) Anki Deck** (1.266 catatan · 1.839 kartu), proyek terpisah dari deck Pelajaran 1–10.

### Added
- Crosscheck seluruh md Pelajaran 11–20 vs scan PDF (60 halaman, PDF 92–151); 21 temuan diperbaiki (2 md-error + 19 typo buku), lihat `CROSSCHECK.md`.
- Kosakata: 586 catatan — 573 dua arah JP↔ID + English gloss turunan, 13 satu arah (11 referensi Pel. 12, `熱が あります`, `茶道`).
- Grammar — Pola: 52 kartu teori tata bahasa (judul dengan kurung siku peran & tanda `+`, garis pemisah pendek antar sub-poin, aturan & tabel bentuk & contoh).
- Latihan type-in (native `{{type:Typed}}` / `#typeans`, keyboard HP didukung, tanpa tombol Periksa): `Latihan::Bunpou` 44 kartu isian rumpang + `Latihan::Kotoba` 504 kartu arti → kata Jepang. Prompt Kotoba bebas dari bocoran jawaban.
- Simulasi JLPT: 80 soal (8/pelajaran) — 4 **Bun no Bunpou 1** (rumpang partikel/bentuk), 1 **Yomi** (kanji → hiragana), 1 **Hyoki** (hiragana → kanji), 2 **Bun no Bunpou 2** (susun kalimat, posisi ？ bervariasi 5× tiap posisi). Opsi A–D bisa diklik, pembahasan Indonesia, kanji ber-ruby.
- Tampilan: panel centered, aksen warna per kategori (Kosakata terakota, Grammar teal, JLPT indigo, Latihan plum), mengikuti tema terang/gelap Anki (`var(--canvas)` + `mn-dark`), responsif HP, furigana klik (default tersembunyi).
- Struktur per pelajaran: `Grammar`, `Kosakata`, `Latihan` (→ `Bunpou`, `Kotoba`), `Simulasi JLPT`; root `Minna no Nihongo I (Pelajaran 11 - 20)`.
- Ekspor CSV (55 file), dokumentasi pack, `check.py` 11/11 PASS.

### Notes
- CR-1: 8 bagian grammar tanpa contoh bernomor (L11 §1, L14 §1, L14 §2, L17 §1, L18 §1, L19 §1, L20 §1, L20 §2) hanya punya kartu Pola.
- Pel. 20 tabel ilustrasi `Ucapan dalam gambar` tidak dijadikan kartu (teks referensi budaya); Pel. 12 nama tempat/perayaan → kartu satu arah JP→bacaan.
- Buku sumber berhak cipta (3A Corporation); deck untuk belajar pribadi.
