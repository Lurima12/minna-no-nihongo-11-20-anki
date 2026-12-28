# ARCHITECTURE.md — Environment, layout, pipeline (Pelajaran 11–20)

## Environment

| Tool | Value | Use |
| --- | --- | --- |
| Python | 3.14.4 | build scripts |
| genanki | 0.13.1 (in project `.venv`) | .apkg generation |
| Pillow | 12.1.1 | page crops for crosscheck only |
| pdftoppm | `/bin/pdftoppm` | render PDF pages at 150 dpi |
| PDF scan | `Minna No Nihongo I Terjemahan dan Keterangan Tata Bahasa-2.pdf` (205 pp., no text layer) | crosscheck reference |
| md source | `Downloads/Compressed/pelajaran-11-20/pelajaran-11..20.md` | copied to `source/` |

Mapping: print page = PDF page − 22. Pelajaran N (11–20) → PDF pages `92+6(N−11)` … `97+6(N−11)`.

## Folder layout

```
minna-11-20-anki/
├── AGENTS.md DESIGN.md CRITERIA.md ARCHITECTURE.md PROGRESS.md CHANGELOG.md CROSSCHECK.md README.md
├── source/original/pelajaran-11..20.md (+ SHA256SUMS)   # baseline
├── source/pelajaran-11..20.md                           # corrected working copies
├── data/lessons-11..20.json, notes.json, manifest.json, coverage.json
├── src/parse_md.py, content_en.py, content_cloze.py, content_jlpt.py, content_jlpt_variants.py, typein.js, build.py, check.py
├── export/minna-11-20.apkg, export/csv/*.csv (55 files)
├── checks/latest.json, checks/history.log
├── docs/release-v1.0.0.md (release notes)
└── work/ (gitignored: pdf pages, crops, crosscheck reports), .venv/ (gitignored)
```

## Pipeline

```
PDF pages (work/pdf/pages/p-092..p-151.jpg) ── visual review per lesson → source/*.md corrected (CROSSCHECK.md)
source/*.md ── parse_md.py ──► data/lessons-11..20.json (vocab rows, grammar sections, examples, tables)
data + derived content (content_en.py, content_cloze.py, content_jlpt.py, content_jlpt_variants.py)
        ── build.py ──► data/notes.json, export/csv (55), export/minna-11-20.apkg, manifest, coverage
        ── check.py ──► checks/latest.json (C1–C11)
```

## Parser adaptations for Pelajaran 11–20

- Skips Pel. 20 III table `Ucapan dalam gambar` (cultural illustration bubbles; recorded as skipped reference, not cards).
- Handles Pel. 12 single-column table `Nama tempat/perayaan (Jepang)` → one-way JP→reading reference notes (`tempat-perayaan`).
- Splits book parenthetical `(frase Kata Benda: …)` from Pel. 18 §2 examples into the example's rest lines (so sentences stay clean; furigana added to the parenthetical in `source/pelajaran-18.md`).
- Existing special cases (country table, family hints, counters, colour table, `display_term` aligner, name table, etc.) carried over unchanged.
- `KANJI_RUN_RE` accepts digits before parenthetical kana (`4(よっ)つ` → `よっつ`) for Latihan accepted forms.

## Decisions

| ID | Decision |
| --- | --- |
| D1 | Separate project & deck: root `Minna no Nihongo I (Pelajaran 11 - 20)`, GUID seed `minna11-20`, apkg `minna-11-20.apkg`; existing 1–10 project untouched; importable side by side. |
| D2 | Same note types/templates/CSS as the 1–10 deck (Kosakata 2 arah, Kosakata JP→ID, Grammar Pola, Latihan Type-in, JLPT Simulasi with field `Variant`). |
| D3 | CR-1 (this project): 8 grammar sections without numbered source examples get Pola only (no Latihan Bunpou): L11 §1, L14 §1, L14 §2, L17 §1, L18 §1, L19 §1, L20 §1, L20 §2. |
| D4 | English gloss authored (586), tag `derived-en`; JLPT 80 items derived (`Bun no Bunpou 1` 40, `Yomi` 10, `Hyoki` 10, `Bun no Bunpou 2 ★` 20), tag `derived`. |
| D5 | Latihan uses native `{{type:Typed}}` / `#typeans`; no Periksa button; `Accepted` + `typein.js` kept as reference data only. |
| D6 | Crosscheck fixes: 2 md-errors + 19 book typos corrected in `source/` (logged in `CROSSCHECK.md`); baseline in `source/original/`. |
| D7 | Pel. 12 place/festival table → one-way JP→reading cards (generic meaning "nama tempat/perayaan (Jepang)"); Pel. 20 `Ucapan dalam gambar` not carded (reference text). |

## Release (planned follow-up)

- `docs/release-v1.0.0.md` prepared; new repository / release to be created after user confirmation (same policy as Pelajaran 1–10: private by default because source book is copyrighted; no credentials in repo/history).
