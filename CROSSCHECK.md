# CROSSCHECK.md — Markdown vs PDF scan (Pelajaran 11–20)

Reference PDF: `Minna No Nihongo I Terjemahan dan Keterangan Tata Bahasa-2.pdf` (205 pp., scanned, no text layer).
Mapping: print page = PDF page − 22. Pelajaran N (11–20) → PDF pages `92+6(N−11)` … `97+6(N−11)` (6 pages each).
Rendered evidence: `work/pdf/pages/p-092..p-151.jpg` (150 dpi, gitignored). Per-lesson reviewer notes: `work/crosscheck/lesson-XX.md`.

## Result — 2026-12-28

- All 10 lessons (60 pages, print 70–129 / PDF 92–151) reviewed against `source/original/pelajaran-11..20.md`.
- **21 findings**: **2 md-errors** (Pel. 13 `makasan`; Pel. 14 `切符売(きっぷう)り場(ば)`) + **19 book typos/misprints**; all 21 fixed in the working copy (`source/pelajaran-XX.md`), baseline preserved in `source/original/`.
- Extra editorial furigana added to the book's two parenthetical notes in Pel. 18 §2 (`漢字(かんじ)を 読(よ)む こと`, `カードで 払(はら)う こと`) so the cards follow the ruby rule (meaning unchanged).
- Reviewer method: one reviewer per lesson (10 parallel agents) compared every md line with the 6 rendered pages + zoomed crops; agent reviewed the reports and spot-verified fixes.

## Sign-off table

| Lesson | PDF pages (print) | Reviewed on | Open items | Status |
| --- | --- | --- | --- | --- |
| 11 | 92–97 (70–75) | 2026-12-28 | 0 | done — 4 book typos |
| 12 | 98–103 (76–81) | 2026-12-28 | 0 | done — 2 book typos |
| 13 | 104–109 (82–87) | 2026-12-28 | 0 | done — 1 md-error |
| 14 | 110–115 (88–93) | 2026-12-28 | 0 | done — 1 md-error + 2 book typos |
| 15 | 116–121 (94–99) | 2026-12-28 | 0 | done — 1 book typo |
| 16 | 122–127 (100–105) | 2026-12-28 | 0 | done — 2 book typos |
| 17 | 128–133 (106–111) | 2026-12-28 | 0 | done — clean |
| 18 | 134–139 (112–117) | 2026-12-28 | 0 | done — clean |
| 19 | 140–145 (118–123) | 2026-12-28 | 0 | done — 3 book typos |
| 20 | 146–151 (124–129) | 2026-12-28 | 0 | done — 5 book typos/punctuation |

## Findings (all rows, all fixed)

| # | Pel. | Section / md line | MD baseline text | PDF text | Print p. | Class | Correction applied |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 11 | I. Kosa Kata l.24 | `とお \| 10 \| sepukuh` | sepukuh | 70 | book-typo | sepuluh |
| 2 | 11 | II Contoh Kalimat 3 l.103 | Apakah di Universiras Fuji | Universiras | 72 | book-typo | Universitas |
| 3 | 11 | III Menu l.175 | minuman coktat | coktat | 73 | book-typo | coklat |
| 4 | 11 | IV.4 heading l.275 | だけ／Kata Bend だけ | Kata Bend | 75 | book-typo | Kata Benda |
| 5 | 12 | 会話 proper nouns l.69 | paling ternekal di Kyoto | ternekal | 77 | book-typo | terkenal |
| 6 | 12 | II Contoh Kalimat 5 l.99 | Lebih cepat dengn kereta | dengn | 78 | book-typo | dengan |
| 7 | 13 | II Percakapan l.92 | ingin makan makasan Jepang | makanan | 84 | md-error | makanan |
| 8 | 14 | III Stasiun l.135 | 切符売(きっぷう)り場(ば) | 切符(きっぷ)売(う)り場(ば) | 91 | md-error | 切符(きっぷ)売(う)り場(ば) (reading きっぷうりば) |
| 9 | 14 | III Stasiun l.159 | ～着 \| berangkat ke ～, tiba pukul ～ | same | 91 | book-typo | tiba di ～, tiba pukul ～ |
| 10 | 14 | IV.5 l.254 | si pembicaea | pembicaea | 93 | book-typo | pembicara |
| 11 | 15 | II Percakapan l.84 | Saya teringat ingat keluarga saya. | teringat ingat | 96 | book-typo | Saya teringat keluarga saya. |
| 12 | 16 | III ATM l.145 | pembaharuan buku catatatan bank | catatatan | 103 | book-typo | catatan |
| 13 | 16 | IV.6 l.257 | meminta untuk menuntukan satu | menuntukan | 105 | book-typo | menentukan |
| 14 | 19 | II Pola Kalimat 3 l.58 | Secara pelelahan-lahan menjadi panas. | pelelahan-lahan | 120 | book-typo | perlahan-lahan |
| 15 | 19 | III 歌舞伎 l.107 | *Kabuki* (Drama Taradisional Jepang) | Taradisional | 121 | book-typo | Tradisional |
| 16 | 19 | III 柔道 l.111 | *Judo* (Olahgara Tradisional Jepang) | Olahgara | 121 | book-typo | Olahraga |
| 17 | 20 | III l.101 | anak lakil-laki | lakil-laki | 127 | book-typo | laki-laki |
| 18 | 20 | III l.101 | sebagai ganti panggilan oleh dari adik laki-laki | panggilan oleh dari | 127 | book-typo | sebagai ganti dipanggil oleh adik laki-laki |
| 19 | 20 | III l.101 | istri memanggil suam, dengan | suam, | 127 | book-typo | suami dengan |
| 20 | 20 | IV.2 l.135 | orang itu gerenasi yang sama | gerenasi | 128 | book-typo | generasi |
| 21 | 20 | IV.3 ⑧ l.194 | ……Ya, pedas, tetapi enak. | Ya, pedas, tetapi enak. | 129 | book punctuation | Ya, pedas, tetapi enak. |

## Non-material differences left as printed

| Pel. | Detail | Handling |
| --- | --- | --- |
| 13 | IV.3 heading: book uses a stacked brace (Kata Kerja (Bentuk ます)／Kata Benda → に 行きます…) | md flattens to one line; meaning unchanged, kept |
| 16 | IV.1 table prints おおきーい → おおきーくて etc. (dash-like mark in book) | kept as printed |
| 18 | IV.1 conjugation tables omit the book's deletion-dash mark | representational only; kept |
| all | md editorial notes (furigana explanation, "Di buku, …", stage-separator markers) | intentional annotations, kept |

## Notes on scope

- All 21 findings are fixed; no `discuss` items remain open.
- **Secondary crosscheck (internet)** is allowed by the user as an optional secondary source; not needed for this batch because every issue was legible in the PDF.
- **Coverage notes (deck building):** Pel. 20 table "Ucapan dalam gambar" (5 utterance bubbles in a cultural note) is reference text, not vocabulary — skipped from cards and documented in `PROGRESS.md`; Pel. 12 place/festival table ("Nama tempat/perayaan") is included as one-way JP→reading reference cards.
