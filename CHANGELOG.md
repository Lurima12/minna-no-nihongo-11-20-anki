# Changelog

All notable changes to this project are documented here. Format follows Keep a Changelog; content stages use dated labels (UTC+7).

## [1.0.5] - 2026-12-30

### Diubah
- Repositori dipublikasikan; ditambahkan [`DISCLAIMER.md`](DISCLAIMER.md) dan penafian di README (proyek penggemar tidak resmi, tidak berafiliasi dengan 3A Corporation, materi buku untuk belajar pribadi).
- Tidak ada perubahan isi kartu/deck.

## [1.0.4] - 2026-12-28

### Diubah
- **Singkatan peran di pola grammar:** `[Kata Benda₁]` → `[KB₁]`, `[Kata Sifat]` → `[KS]`, `[Kata Kerja]` → `[KK]`, `[Kata Kerja Transitif]` → `[KK Transitif]`, `[Kata Tanya]` → `[KT]`, `[Kata Keterangan]` → `[KKet]`, `[Kata Keterangan Bilangan]` → `[KKet Bilangan]`, `[Kata Bantu Bilangan]` → `[KBil]`; subskrip/keterangan dipertahankan (mis. `[KB₁]`, `[KB (waktu)]`). Berlaku di judul Pola, Meta Latihan Bunpou, aturan, catatan, dan sel tabel.
- **Footnote singkatan** `.abbr-legend` di bawah judul pola menjelaskan singkatan yang dipakai (mis. `KB = Kata Benda · KS = Kata Sifat`).
- **Titik-titik `……` dihapus dari judul pola** (L12 §4 & §5): sebelumnya hanya tampil literal tanpa fungsi; di baris dialog `……` tetap berfungsi sebagai penanda balasan (`→`).
- Jumlah tetap **1.266 catatan · 1.839 kartu**; pemeriksaan **11/11 PASS** (C5 kini memeriksa singkatan + footnote).

## [1.0.3] - 2026-12-28

### Ditambahkan
- Baris **Romaji** pada sisi belakang kartu Latihan (Kotoba & Bunpou) sebagai bantuan pengucapan; tanda baca Jepang dinormalisasi ke ASCII.

### Diperbaiki
- Simulasi JLPT: menghilangkan petunjuk visual jawaban benar — opsi diseragamkan (tidak ada lagi opsi yang "berbeda sendiri", mis. satu-satunya kanji atau tanda baca bocor):
  - L11 Bun no Bunpou 1: `4つ/4人/4台/4枚` → `よっつ/よにん/よだい/よまい`.
  - L12 Bun no Bunpou 1: `の 中で` → `の なかで`; L13 Bun no Bunpou 1: `何か` → `なにか`.
  - L11 Bun no Bunpou 2: opsi `4つ(よっつ)` → `4つ` (tanda kurung literal hilang); L12 Yomi: `4つ(よっつ)` → `4(よっ)つ` ber-ruby.
- Kunci jawaban diseimbangkan A–D: Bun no Bunpou 1 10× tiap huruf (tiap pelajaran A–D masing-masing sekali), Bun no Bunpou 2 5× tiap huruf, Yomi/Hyoki 2–3× tiap huruf.
- Format furigana penghitung angka (`4(よっ)つ`) kini dirender sebagai ruby dengan benar (pola, latihan, dan soal).
- Jumlah tetap **1.266 catatan · 1.839 kartu**; pemeriksaan **11/11 PASS**.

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
