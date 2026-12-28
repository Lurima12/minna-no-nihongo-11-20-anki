# DESIGN.md — Minna no Nihongo I (Pelajaran 11–20)

## Goal

A **separate** Anki deck for Minna no Nihongo I Lessons 11–20, same learner experience as the Pelajaran 1–10 deck: Kosakata (memorise), Grammar (Pola theory), Latihan type-in (Bunpou + Kotoba), Simulasi JLPT (clickable MCQ with 4 variations). Deck file: `export/minna-11-20.apkg`; root deck `Minna no Nihongo I (Pelajaran 11 - 20)`; it can be imported alongside the 1–10 deck (no shared GUIDs/decks).

## Deck tree

```
Minna no Nihongo I (Pelajaran 11 - 20)
└── Pelajaran 11 … Pelajaran 20
    ├── Grammar            (Pola: 52 teori tata bahasa)
    ├── Kosakata           (586 catatan: 573 dua arah + 13 satu arah)
    ├── Latihan            (parent) → Bunpou (44 type-in) / Kotoba (504 type-in)
    └── Simulasi JLPT      (80 soal: 4 Bun no Bunpou 1 + 1 Yomi + 1 Hyoki + 2 Bun no Bunpou 2 per pelajaran)
```

Tags: `pelajaran-11..20`, `kosakata`/`ungkapan`/`referensi`, `grammar`/`pola`, `latihan`+`latihan-bunpou`/`latihan-kotoba`, `jlpt`+`derived`+`bunpou1`/`hyoki-yomi`/`yomi`/`hyoki`/`bunpou2`, `derived-en`.

## Card types (same note types/templates as 1–10 deck)

| Note type | Cards | Front | Back |
| --- | ---: | --- | --- |
| Kosakata 2 arah | 2 | JP→ID: Term ber-ruby; ID→JP: MeaningID (+ Hint) + English | Reading, meaning, English, note |
| Kosakata 1 arah | 1 | Term ber-ruby | Reading, meaning, English, note. 13 note: 11 referensi Pel. 12 (10 nama tempat/perayaan + ジャパン) + 熱が あります (L17) + 茶道 (L19) |
| Grammar — Pola | 1 | Chip `Pelajaran NN · Pola N` + judul pola (singkatan peran `[KB]`/`[KS]`/`[KK]` + tanda `+`) + footnote singkatan | Aturan (dengan garis pemisah pendek antar sub-poin bernomor), tabel bentuk, 2 contoh, catatan |
| Simulasi JLPT | 1 | Chip `Pelajaran NN · Simulasi JLPT · Varian`; varian `Bun no Bunpou 1` (rumpang), `Yomi` (kanji tebal → hiragana), `Hyoki` (hiragana tebal → kanji), `Bun no Bunpou 2` (4 rumpang, ？ bervariasi); opsi A–D klik-able | Jawaban + kalimat lengkap + pembahasan |
| Latihan (Type-in) — Kotoba | 1 | Chip plum `Pelajaran NN · Latihan Kotoba`, arti ID (+ Hint) + English (bacaan kana di catatan di-mask `…`), input native `{{type:Typed}}` | Kata ber-ruby, reading, arti, English, catatan |
| Latihan (Type-in) — Bunpou | 1 | Chip `Pelajaran NN · Latihan Bunpou`, kalimat dengan ［ ］ (tanpa judul pola), input native `{{type:Typed}}` | Judul pola, kalimat lengkap dengan jawaban disorot, terjemahan, pembahasan |

### Rules carried over from the 1–10 deck

- **Furigana klik:** ruby HTML (`rt` 0.45em, `top:-.25em`), hidden by default; clicking `<ruby>` toggles `.show-rt`; works without JS (visible fallback).
- **Theme:** light/dark follows Anki (`var(--canvas)` + night classes + JS `mn-dark`); category accents (Kosakata terakota, Grammar teal, JLPT indigo, Latihan plum); centered `.mn` panel; responsive `@media (max-width:560px)` & `(max-width:380px)`; tables `overflow-x:auto`.
- **Latihan:** native `{{type:Typed}}` (`#typeans`) so AnkiDroid/AnkiMobile open the keyboard; no Periksa button; user types hiragana/katakana/romaji then presses **Tampilkan Jawaban**. Prompt Kotoba masks kana answers; prompt Bunpou has no pattern title. Field `Accepted` + `src/typein.js` kept as reference only.
- **Grammar presentation:** role labels are abbreviated and wrapped in square brackets — `[KB₁]`, `[KB (waktu)]`, `[KB₂ (posisi)]`, `[KS]`, `[KK]`, `[KK Transitif]`, `[KT]`, `[KKet Bilangan]`, `[KBil]`, plus `[tempat]`/`[Tempat]` — with a small footnote `.abbr-legend` under the pattern title explaining the abbreviations used (e.g. `KB = Kata Benda · KS = Kata Sifat`); `+` between pattern components (`[KB (waktu)] + に + [KK]`); short `<hr class="rule-sep">` between numbered sub-points. The reply marker `……` is stripped from pattern titles (kept/functional only in dialogue lines, rendered as `→`).
- **Dialog lines:** leading `……` stripped on display; reply line rendered as `.line.reply` with `→`; Indonesian translations `.line.id` muted.
- **JLPT clickable options:** buttons with `__jlptPick`: green correct / red wrong, feedback `✓ Benar!` / `✗ Belum tepat. Jawaban benar ditandai hijau.`; Show Answer reveals explanation. Yomi/Hyoki target underlined `.q-target`; Hyoki kanji options intentionally without furigana; Bun no Bunpou 2 shows 4 blanks with one `.blank.target ？`, `star` position varies (balanced 5× each position across 20 items).
- **Masking & sandbox:** `mask_answer_text` hides accepted kana in Kotoba prompts; `ruby_keep` preserves spaces in assembled sentences.

## Content scope (Pelajaran 11–20)

- **Kosakata:** every row in `## I. Kosa Kata`, `### 練習 C`, `### 会話`, extra word/name tables, and `## III. Kata-Kata Referensi dan Informasi`.
  - L11 Menu (34 items), L12 place/festival list (10 rows, one-way JP→reading) + conversation words, L13 town/building lists, L14 station, L15 occupations, L16 ATM, L17 body/illness, L18 movements, L19 traditional culture/entertainment, L20 calling people — Pel. 20 illustration-utterance table ("Ucapan dalam gambar", 5 rows) is cultural reference text and is **not** carded (documented).
- **Grammar:** 52 sections; **8 sections carry no numbered example** in the book (CR-1): L11 §1, L14 §1, L14 §2, L17 §1, L18 §1, L19 §1, L20 §1, L20 §2 → Pola card only; Latihan Bunpou covers the 44 sections with examples.
- **Latihan Kotoba:** 504 of 573 two-way vocab notes (clean kana reading); skipped ones contain Latin/digits or duplicate prompts.
- **Simulasi JLPT:** 80 derived items (40 Bun no Bunpou 1 + 10 Yomi + 10 Hyoki + 20 Bun no Bunpou 2), based on grammar/vocab up to each lesson; not real JLPT questions.

## Build result (2026-12-28)

- **1.266 catatan → 1.839 kartu**: Kosakata 586 (573 dua arah = 1.146 kartu; 13 satu arah = 13 kartu), Grammar Pola 52, Latihan Kotoba 504, Latihan Bunpou 44, Simulasi JLPT 80.
- Deck rows 72 (1 root + 10 Pelajaran + 10×6 subdeck + Default). CSV 55 file (5 groups × all + L11..L20).
- Crosscheck: 21 findings (2 md-errors + 19 book typos) all fixed; see `CROSSCHECK.md`.

## Acceptance checklist

- [x] R1 deck tree as above, separate root `Minna no Nihongo I (Pelajaran 11 - 20)`
- [x] R2 two-way vocab + ID/EN; 13 one-way notes
- [x] R3 coverage 586/586 parsed vocab rows → notes
- [x] R4 expressions present (`ungkapan`)
- [x] R5 Grammar = Pola only (52); Latihan Bunpou = 44 type-in for sections with source examples (8 CR-1 exceptions)
- [x] R6 8 clickable JLPT items per lesson (4 Bun no Bunpou 1 + 1 Yomi + 1 Hyoki + 2 Bun no Bunpou 2), explained, `derived`
- [x] R7 no romaji in Japanese fields; kanji ruby-wrapped (Yomi/Hyoki targets & Hyoki options excepted by design); reading kana-only
- [x] R8 CSV exports mirror notes (55 files)
- [x] R9 stable GUIDs (`minna11-20` seed; distinct from 1–10 deck)
- [x] R10 centered theme, accent per category, light+dark, ruby spacing/size, responsive, click-to-reveal furigana
- [x] R11 Latihan uses native `{{type:Typed}}` (`#typeans`), pure prompts, no Periksa button
