# PROGRESS.md

```
STATE
milestone:      M4 — Handoff (new deck Pelajaran 11–20)   updated: 2026-12-28 (UTC+7)   by: agent
done:           M0 crosscheck (60 pages, 21 findings fixed, 10/10 signed off); M1 parse (586 vocab, 52 sections, 128 examples);
                M2 content (586 EN glosses, 44 cloze specs, 80 JLPT items); M3 build + check (1.266 notes / 1.839 cards, 11/11 PASS)
in flight:      none
next:           user imports export/minna-11-20.apkg; optional: create GitHub repo + release v1.0.0 (docs/release-v1.0.0.md ready)
blocked by:     none; GUI import / screenshot not run (no display in shell)
```

## Summary

Deck Anki **terpisah** untuk Minna no Nihongo I **Pelajaran 11–20** (file baru, root deck `Minna no Nihongo I (Pelajaran 11 - 20)`), tanpa mengubah deck 1–10. Empat tujuan: Kosakata (hafalan), Grammar (teori Pola), Latihan type-in (Bunpou + Kotoba), Simulasi JLPT (pilihan ganda klik-able; varian Bun no Bunpou 1, Yomi, Hyoki, Bun no Bunpou 2 ★).

## Milestones

| # | Milestone | Status |
| --- | --- | --- |
| M0 | Crosscheck md vs PDF (60 hlm PDF 92–151; 21 temuan) | done (commit awal project) |
| M1 | Parse md → `data/lessons-11..20.json` (586 vocab, 52 sections, 128 examples) | done |
| M2 | Konten turunan: 586 EN gloss, 44 cloze specs, 80 JLPT items | done |
| M3 | Build `.apkg` + 55 CSV + `check.py` 11/11 PASS | done |
| M4 | Docs pack, README, release notes, final commit | done |

## Coverage per lesson (`data/coverage.json`)

| Pel. | Vocab | 2 arah | 1 arah | Pola | JLPT | Latihan Kotoba | Latihan Bunpou | Kartu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 11 | 94 | 94 | 0 | 4 | 8 | 78 | 3 | 281 |
| 12 | 63 | 52 | 11 | 6 | 8 | 45 | 6 | 180 |
| 13 | 67 | 67 | 0 | 5 | 8 | 61 | 5 | 213 |
| 14 | 76 | 76 | 0 | 7 | 8 | 65 | 5 | 237 |
| 15 | 50 | 50 | 0 | 5 | 8 | 48 | 5 | 166 |
| 16 | 64 | 64 | 0 | 6 | 8 | 53 | 6 | 201 |
| 17 | 59 | 58 | 1 | 6 | 8 | 48 | 5 | 184 |
| 18 | 50 | 50 | 0 | 6 | 8 | 49 | 5 | 168 |
| 19 | 41 | 40 | 1 | 4 | 8 | 38 | 3 | 134 |
| 20 | 22 | 22 | 0 | 3 | 8 | 19 | 1 | 75 |
| **Total** | **586** | **573** | **13** | **52** | **80** | **504** | **44** | **1839** |

Notes: `Latihan Bunpou` = 44 bagian IV yang punya contoh bernomor; 8 bagian tanpa contoh = CR-1 (hanya Pola): L11 §1, L14 §1, L14 §2, L17 §1, L18 §1, L19 §1, L20 §1, L20 §2. `Latihan Kotoba` = 504 dari 573 note dua arah (bacaan kana bersih; sisanya mengandung Latin/angka). `1 arah` = 11 referensi Pel. 12 (10 nama tempat/perayaan + ジャパン) + 熱が あります (L17) + 茶道 (L19). `JLPT` = per pelajaran 4 Bun no Bunpou 1 + 1 Yomi + 1 Hyoki + 2 Bun no Bunpou 2 ★.

## Key decisions

- 2026-12-28 — Project terpisah `minna-11-20-anki`; root deck `Minna no Nihongo I (Pelajaran 11 - 20)`; GUID seed `minna11-20`; apkg `export/minna-11-20.apkg`; deck 1–10 tidak disentuh.
- 2026-12-28 — Pipeline, note type, template, CSS, tema terang/gelap, furigana klik, Latihan native `{{type:Typed}}` (tanpa tombol Periksa), JLPT klik-able + varian Bun no Bunpou 1 / Yomi / Hyoki / Bun no Bunpou 2 ★ diadopsi dari project 1–10 (sesuai keputusan user sebelumnya).
- 2026-12-28 — CR-1(11–20): 8 bagian tanpa contoh bernomor → tanpa Latihan Bunpou.
- 2026-12-28 — Pel. 20 tabel `Ucapan dalam gambar` (5 baris) = teks referensi budaya, tidak dijadikan kartu; Pel. 12 tabel `Nama tempat/perayaan (Jepang)` (10 baris) → kartu satu arah JP→bacaan; contoh L18 §2 `(frase Kata Benda: …)` dipisah ke baris terjemahan + furigana editorial.
- 2026-12-28 — Crosscheck: 21 temuan (2 md-error: L13 `makasan`, L14 `切符売(きっぷう)り場(ば)`; 19 typo buku) diperbaiki di `source/`; baseline di `source/original/`.
- 2026-12-28 — `KANJI_RUN_RE` menerima angka sebelum furigana (`4(よっ)つ` → `よっつ`) untuk Latihan accepted.

## File map

- Docs: `AGENTS.md`, `DESIGN.md`, `CRITERIA.md`, `ARCHITECTURE.md`, `CROSSCHECK.md`, `CHANGELOG.md`, `README.md`, `docs/release-v1.0.0.md`
- Source: `source/original/pelajaran-11..20.md` + `source/original/SHA256SUMS`; `source/pelajaran-11..20.md`
- Code: `src/parse_md.py`, `src/content_en.py`, `src/content_cloze.py`, `src/content_jlpt.py`, `src/content_jlpt_variants.py`, `src/typein.js`, `src/build.py`, `src/check.py`
- Generated: `data/lessons-11..20.json`, `data/notes.json` (1.266 note), `data/manifest.json`, `data/coverage.json`, `export/minna-11-20.apkg`, `export/csv/*.csv` (55), `checks/latest.json`, `checks/history.log`
- Scratch (gitignored): `work/pdf/pages/p-092..151.jpg`, `work/crops/`, `work/crosscheck/`, `.venv/`

## Verification log

- 2026-12-28 — PDF scan 205 pp. (no text layer); rendered 60 lesson pages (PDF 92–151, print 70–129) at 150 dpi → `work/pdf/pages/` (60 files).
- 2026-12-28 — M0 crosscheck: 10/10 lessons reviewed (reports in `work/crosscheck/lesson-11..20.md`); **21 findings** (2 md-errors + 19 book typos); 21 lines changed (diff original vs corrected); `CROSSCHECK.md` signed off 10/10.
- 2026-12-28 — `src/parse_md.py`: vocab 586 (both 573, jp_only 13), grammar_sections 52, examples 128, unhandled 2 (both intentional: L12 place table handled, L20 skipped table noted).
- 2026-12-28 — `src/content_en.py` lengths validated 586/586 (94/63/67/76/50/64/59/50/41/22).
- 2026-12-28 — `src/build.py`: notes 1.266, cards 1.839; kinds {vocab 586, latihan_kosakata 504, pola 52, latihan_grammar 44, jlpt 80}; apkg 1.110.234 byte; CSV 55 file; deck rows 72.
- 2026-12-28 — `src/check.py`: **11/11 PASS** — C1 10/10; C2 21/21; C3 bad=0; C4 586/586; C5 sections 52 pola 52 latihan_grammar 44 rumpang 0; C6 items 80 star_positions {1:5,2:5,3:5,4:5}; C7 notes/cards/decks cocok, wrapper/CSS/JS checks true, 55 CSV; C8 dup=0; C9 bad=0; C10 docs; C11 latihan_kosakata 504, latihan_grammar 44, leaks=0.
- Not run: GUI import Anki & visual screenshot (no display); JS syntax checked via template script check.

## Assumptions

- Uploaded PDF `-2.pdf` is the reference edition (2nd ed., Indonesian, 205 pp.); mapping print = PDF − 22 verified (header p.92–151).
- Book typos dikoreksi di working copy; baseline asli di `source/original/`.
- English gloss & JLPT items derived (tag `derived-en` / `derived`); soal JLPT bukan soal asli.
- Buku sumber berhak cipta; deck untuk belajar pribadi (tidak dipublikasikan tanpa izin).

## Open questions

- Publikasi repo/rilis untuk deck 11–20 (mis. repo baru `minna-no-nihongo-11-20-anki` privat + rilis v1.0.0) belum dilakukan — menunggu konfirmasi user.

## Known issues

- None failing. Catatan: 8 bagian grammar tanpa contoh tidak punya kartu Latihan Bunpou (hanya Pola).
- Interaksi JS (klik opsi JLPT, furigana klik) paling andal di aplikasi Anki; AnkiWeb dukungan JS terbatas.

## Build / run / review

```bash
cd minna-11-20-anki
.venv/bin/python src/parse_md.py
.venv/bin/python src/build.py
.venv/bin/python src/check.py     # 11/11 PASS
```

Review: impor `export/minna-11-20.apkg` → deck `Minna no Nihongo I (Pelajaran 11 - 20)` → `Pelajaran 11` (Grammar / Kosakata / Latihan / Simulasi JLPT).

## Credits

- *Minna no Nihongo I*, 2nd ed., 3A Corporation — terjemahan & keterangan tata bahasa Indonesia (salinan pribadi user).
- English gloss, JLPT simulation, cloze specs: disusun agent, ditandai derived.
