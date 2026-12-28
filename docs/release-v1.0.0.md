# v1.0.0 — Minna no Nihongo I (Pelajaran 11–20) Anki Deck

Rilis pertama deck Anki interaktif untuk **Minna no Nihongo I Pelajaran 11–20** (edisi Indonesia, 2nd ed.) — file deck terpisah dari Pelajaran 1–10.

## Unduhan
- `minna-11-20.apkg` — impor langsung ke Anki (desktop / AnkiDroid / AnkiMobile). Bisa diimpor berdampingan dengan deck Pelajaran 1–10.

## Yang ada di versi ini (1.266 catatan · 1.839 kartu)
- **Kosakata**: 586 catatan — 573 dua arah JP↔ID + English gloss, 13 satu arah (11 referensi Pel. 12, `熱が あります`, `茶道`).
- **Grammar (Pola)**: 52 kartu teori tata bahasa; label peran dalam kurung siku (`[Kata Benda₁]`, `[Kata Kerja]`), tanda `+` pada judul pola, garis pemisah antar sub-poin, contoh dialog dengan panah `→`.
- **Latihan (type-in)**: `Latihan::Bunpou` 44 kartu (isi rumpang) + `Latihan::Kotoba` 504 kartu (arti → kata Jepang). Kolom ketik native Anki (`{{type:Typed}}`) — keyboard HP muncul otomatis; ketik hiragana/katakana/romaji lalu tekan **Tampilkan Jawaban**.
- **Simulasi JLPT**: 80 soal (8/pelajaran) — 4 Bun no Bunpou 1, 1 Yomi (baca kanji), 1 Hyoki (tulis kanji), 2 Bun no Bunpou 2 ★ (susun kalimat; posisi ★ bervariasi). Opsi A–D bisa diklik, pembahasan Indonesia, kanji ber-ruby.
- **Tampilan**: panel centered, aksen warna per kategori (Kosakata terakota, Grammar teal, JLPT indigo, Latihan plum), mengikuti tema terang/gelap aplikasi Anki, responsif di HP, furigana klik (default tersembunyi).
- **Struktur per pelajaran**: `Grammar`, `Kosakata`, `Latihan` (→ `Bunpou`, `Kotoba`), `Simulasi JLPT`.
- Sumber sudah di-crosscheck baris-per-baris terhadap PDF buku: 21 temuan diperbaiki (2 md-error + 19 typo buku; `CROSSCHECK.md`).

## Cara pasang
1. Unduh `minna-11-20.apkg` di bawah.
2. Anki → File → Import → pilih file → Import.
3. Jika pernah impor versi lama, hapus deck lama dulu lalu impor ulang.

## Catatan
- Soal Simulasi JLPT adalah soal latihan turunan, bukan soal JLPT asli.
- 8 bagian grammar tanpa contoh bernomor (L11 §1, L14 §1, L14 §2, L17 §1, L18 §1, L19 §1, L20 §1, L20 §2) hanya punya kartu Pola.
- Materi buku *Minna no Nihongo I* berhak cipta 3A Corporation; deck untuk belajar pribadi.
- Pemeriksaan build: 11/11 PASS (`checks/latest.json`).
