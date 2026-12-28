# AGENTS.md — Minna no Nihongo I (Pelajaran 11–20) Anki Deck

## Role and goal

Build a separate Anki deck for **Minna no Nihongo I Lessons 11–20** (Vocabulary, Grammar theory, Latihan type-in, Simulasi JLPT), sourced from the user's `pelajaran-11..20.md` files after a line-by-line crosscheck against the PDF scan. Does not touch or reuse the existing Pelajaran 1–10 deck. Deliverable: `export/minna-11-20.apkg` + CSV exports.

## Read order

1. `PROGRESS.md` (STATE block first) → 2. `DESIGN.md` → 3. `CRITERIA.md` → 4. `ARCHITECTURE.md` → 5. `CROSSCHECK.md` (when touching source/content) → 6. `CHANGELOG.md`.

## Precedence

User instruction > `CRITERIA.md` > `DESIGN.md` > `ARCHITECTURE.md` > `PROGRESS.md` notes. Conflicts are reported, never silently resolved.

## Rules

1. Source of truth: `source/pelajaran-11..20.md` (corrected). Baseline untouched in `source/original/` (+ `SHA256SUMS`). Never edit `source/original/`.
2. Japanese strings in cards must come verbatim from the corrected Markdown (crosschecked vs PDF); never invent words/readings/translations/example sentences.
3. Derived content only where `DESIGN.md` allows: English gloss (`derived-en`), Simulasi JLPT items (`derived`), Latihan answers reference. Never claim derived items are real JLPT questions.
4. Run `src/check.py` before claiming a milestone done; record real results in `PROGRESS.md`.
5. After each stage: update `PROGRESS.md` + `CHANGELOG.md`, commit (Conventional Commits).
6. Scope: Pelajaran 11–20 only. Do not modify the Pelajaran 1–10 project.

## Safety

- No secrets/credentials in any file. Book content is copyrighted (3A Corporation) — personal study; do not publish publicly without rights.
- `work/` (rendered PDF pages, crops, crosscheck scratch) and `.venv/` stay gitignored.

## Quick reference

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/parse_md.py   # source/*.md -> data/lessons-XX.json
.venv/bin/python src/build.py      # -> data/notes.json, export/csv, export/minna-11-20.apkg
.venv/bin/python src/check.py      # C1–C11 verification -> checks/latest.json
```
