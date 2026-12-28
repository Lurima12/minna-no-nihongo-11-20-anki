# CRITERIA.md — What "good enough" means (Pelajaran 11–20)

| ID | Criterion | Threshold | How measured | Recorded in |
| --- | --- | --- | --- | --- |
| C1 | Crosscheck completeness | all 60 PDF pages (print 70–129 / PDF 92–151) reviewed | CROSSCHECK sign-off table 10/10 | `checks/latest.json` |
| C2 | Fix accuracy | 21 changed lines documented as 21 finding rows (2 md-errors + 19 book typos) | diff original vs corrected + CROSSCHECK rows | `checks/latest.json` |
| C3 | Source fidelity | 100% vocab terms & grammar examples verbatim in corrected md | substring check | `checks/latest.json` |
| C4 | Vocabulary coverage | every parsed in-scope row → note; missing = 0 (586/586) | parser count vs notes | `checks/latest.json` |
| C5 | Grammar coverage | every `IV.n` section → 1 Pola card in Grammar; every section with ≥1 numbered example → 1 Latihan Bunpou type-in; 8 sections without source examples are the CR-1 exceptions (L11 §1, L14 §1, L14 §2, L17 §1, L18 §1, L19 §1, L20 §1, L20 §2); no rumpang cards in Grammar | notes kind per section | `checks/latest.json` |
| C6 | JLPT simulation | per lesson: 4 Bun no Bunpou 1 + 1 Yomi + 1 Hyoki + 2 Bun no Bunpou 2 ★ (= 8; total 80); 4 unique clickable options A–D per item; answer + explanation; `derived` tag; Bun no Bunpou 2 has 4 blanks incl. exactly one ★ at varied positions (5 each), answer = highlighted fragment in Full; Yomi/Hyoki have `.q-target`; kanji ruby-wrapped (Hyoki options bare by design) | `src/check.py` | `checks/latest.json` |
| C7 | Deck integrity | .apkg zip+SQLite opens; notes/cards = manifest (1.266 / 1.839); 72 deck rows (Default + root `Minna no Nihongo I (Pelajaran 11 - 20)` + Pelajaran 11–20 × {Grammar, Kosakata, Latihan, Latihan::Bunpou, Latihan::Kotoba, Simulasi JLPT}); GUID unique; field counts match; templates wrapped `.mn cat-*`; CSS has nightMode, 4 category accents, ruby tweaks, `.furi-hidden`/`.show-rt`, `.mn-dark`, `@media (max-width: 560px)`; Latihan `{{type:Typed}}` native, no Periksa/checkBtn/typein; JLPT & furigana JS present; 55 CSV files mirror notes | `src/check.py` | `checks/latest.json` |
| C8 | No duplicates | 0 duplicate GUIDs; 0 duplicate ID→JP fronts among two-way notes | `src/check.py` | `checks/latest.json` |
| C9 | Language rules | 0 romaji in Japanese fields (allowlist: IMC, AKC, CD, ATM, SF, VHS, PC, "Thank you"); every kanji ruby-wrapped (`.q-target` on Yomi/Hyoki and Hyoki options exempted); Reading kana-only | `src/check.py` | `checks/latest.json` |
| C10 | Docs/checkpoints | docs pack + PROGRESS STATE block | `src/check.py` + git | `checks/latest.json` |
| C11 | Latihan type-in | Kotoba ≥ 75% of two-way vocab (504/573); Bunpou = every section with examples (44); `Accepted` non-empty JSON list of kana; front/back non-empty; tags `latihan` + `latihan-kotoba`/`latihan-bunpou`; deck = `Pelajaran NN::Latihan::Kotoba`/`::Bunpou`; no answer leak in Kotoba prompts | `src/check.py` | `checks/latest.json` |

## Definition of Done per stage

- Checks pass or deviations logged in `PROGRESS.md`; `PROGRESS.md` STATE + `CHANGELOG.md` updated; git commit per stage; `work/` + `.venv/` gitignored.
- No credentials in files; copyrighted book content for personal study only.

## Latest run

- 2026-12-28 — `checks/latest.json`: **11/11 PASS** (C1–C11). Headline: notes 1.266, cards 1.839, CSV 55 files.
- Not run: interactive GUI import / screenshot (no display in shell); structure verified from `collection.anki2`; JS syntax checked with `node --check`.
