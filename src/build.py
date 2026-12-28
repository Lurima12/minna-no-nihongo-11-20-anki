#!/usr/bin/env python3
"""Build data/notes.json, CSV exports, and export/minna-11-20.apkg.

Run after src/parse_md.py. Pure Python + genanki (venv). See DESIGN.md.
"""
import csv
import glob
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from parse_md import to_ruby_html, base_reading, strip_ruby_md, RE_RUBY, RE_RUBY_DIGIT  # noqa: E402
from content_en import EN  # noqa: E402
from content_cloze import CLOZE  # noqa: E402
from content_jlpt import JLPT  # noqa: E402
from content_jlpt_variants import HYOKI, BUNPOU2  # noqa: E402

import genanki  # noqa: E402

DATA = os.path.join(ROOT, "data")
EXPORT = os.path.join(ROOT, "export")
CSVDIR = os.path.join(EXPORT, "csv")
ROOT_DECK_NAME = "Minna no Nihongo I (Pelajaran 11 - 20)"
LESSONS = list(range(11, 21))
NO_CLOZE_SECTIONS = {(11, 1), (14, 1), (14, 2), (17, 1), (18, 1), (19, 1), (20, 1), (20, 2)}  # CR-1: sections without example sentences


CSS = """
.card {
  --bg:#f5efe3; --panel:#fffdf8; --ink:#26211b; --muted:#7c7265; --line:#e8dec9;
  --teal:#22665f; --teal-soft:#e3f1ee; --ok:#1f6f43; --ok-soft:#e4f3e8; --bad:#b3261e; --bad-soft:#fbe5e2;
  --shadow:0 2px 10px rgba(70,50,20,.09);
  box-sizing:border-box; font-family:"Noto Sans JP","Hiragino Sans","Yu Gothic",sans-serif;
  font-size:22px; line-height:1.7; text-align:center; color:var(--ink);
  background-color:var(--canvas, var(--bg)); padding:20px 14px 30px;
}
.card * { box-sizing:border-box; }
.mn { max-width:720px; margin:0 auto; background:var(--panel); border-radius:20px; border-top:5px solid var(--accent); padding:24px 20px 28px; box-shadow:var(--shadow); overflow-wrap:anywhere; }
.mn.cat-kosakata { --accent:#b4532a; --accent-soft:#fcefdf; --accent-d:#f2a36f; --accent-soft-d:#33261d; }
.mn.cat-grammar  { --accent:#1f6b66; --accent-soft:#e1f0ee; --accent-d:#7fd4cb; --accent-soft-d:#1c2f2e; }
.mn.cat-jlpt     { --accent:#4946a5; --accent-soft:#ebe9fb; --accent-d:#aaa6ff; --accent-soft-d:#242247; }
.mn.cat-latihan  { --accent:#973c72; --accent-soft:#f8e7f1; --accent-d:#f09ac8; --accent-soft-d:#34202e; }
.nightMode .mn, .night_mode .mn, .night-mode .mn, html.nightMode .mn, html.night_mode .mn, html.mn-dark .mn, .mn-dark .mn, html[data-bs-theme="dark"] .mn { --accent:var(--accent-d); --accent-soft:var(--accent-soft-d); }
ruby rt { font-size:.45em; line-height:1; font-weight:400; letter-spacing:0; color:var(--muted); position:relative; top:-.25em; transition:opacity .12s ease; }
.mn.furi-hidden ruby { cursor:pointer; }
.mn.furi-hidden ruby rt { visibility:hidden; opacity:0; }
.mn.furi-hidden ruby.show-rt rt { visibility:visible; opacity:1; }
.chip { display:inline-block; max-width:100%; font-size:12px; font-weight:700; letter-spacing:.09em; text-transform:uppercase; color:var(--accent); background:var(--accent-soft); border-radius:999px; padding:3px 14px; margin-bottom:14px; line-height:1.5; }
.term { font-size:44px; font-weight:700; line-height:1.8; letter-spacing:.02em; }
.reading { display:inline-block; font-size:19px; color:var(--teal); background:var(--teal-soft); border-radius:999px; padding:2px 16px; margin:4px 0 10px; letter-spacing:.06em; }
.meaning { font-size:27px; font-weight:600; line-height:1.5; }
.meaning.big { font-size:34px; }
.en { font-size:17px; color:var(--muted); font-style:italic; margin-top:6px; }
.hint { font-weight:500; font-size:.7em; color:var(--accent); background:var(--accent-soft); border-radius:999px; padding:1px 10px; white-space:nowrap; }
.note { display:inline-block; max-width:620px; font-size:15.5px; text-align:center; color:var(--muted); background:var(--accent-soft); border:1px solid var(--line); border-radius:12px; padding:8px 16px; margin:14px auto 0; }
hr#answer { border:none; height:1px; width:60%; max-width:420px; margin:22px auto; background:linear-gradient(90deg, transparent, var(--line) 15%, var(--line) 85%, transparent); }
.pattern { font-size:27px; font-weight:700; line-height:1.7; }
.pattern.small { font-size:18px; font-weight:600; color:var(--muted); margin-bottom:10px; line-height:1.65; }
.abbr-legend { font-size:12.5px; font-weight:500; color:var(--muted); line-height:1.65; margin-top:8px; letter-spacing:.01em; }
.pattern.small .abbr-legend { font-size:11.5px; margin-top:5px; }
.prompt { font-size:15px; color:var(--muted); margin-top:10px; }
.prompt-block { margin:4px auto; }
.rule { max-width:660px; margin:0 auto; }
.rule p { margin:8px 0; font-size:18.5px; line-height:1.95; text-align:center; }
.rule hr.rule-sep { border:none; height:1px; width:38%; max-width:150px; margin:14px auto; background:linear-gradient(90deg, transparent, var(--accent) 25%, var(--accent) 75%, transparent); opacity:.5; }
.tables { margin:14px auto; overflow-x:auto; max-width:100%; }
.tables table { border-collapse:separate; border-spacing:0; margin:0 auto; font-size:18px; background:var(--panel); border:1px solid var(--line); border-radius:12px; overflow:hidden; }
.tables th { background:var(--accent-soft); color:var(--accent); font-weight:600; padding:6px 14px; border-bottom:1px solid var(--line); }
.tables td { padding:6px 14px; border-top:1px solid var(--line); border-left:1px solid var(--line); }
.tables tr:first-child th + th { border-left:1px solid var(--line); }
.tables td:first-child, .tables th:first-child { border-left:none; }
.examples { margin:16px auto; max-width:680px; }
.examples .ex { background:var(--accent-soft); border-radius:14px; padding:10px 18px; margin:12px auto; }
.examples .jp, .examples .reply { font-size:21px; line-height:2.05; }
.examples .reply { margin-top:6px; }
.examples .reply::before { content:"→ "; color:var(--accent); font-weight:700; }
.examples .id { font-size:15.5px; color:var(--muted); margin-top:2px; }
.sentence { font-size:27px; line-height:2.25; }
.sentence .line, .prompt-block .line, .answer-block .line { margin:2px 0; }
.prompt-block .line, .answer-block .line { font-size:24px; line-height:2.15; }
.line.id { font-size:16px !important; color:var(--muted); margin-top:-4px; line-height:1.65 !important; }
.line.reply { margin-top:10px; }
.line.reply::before { content:"→ "; color:var(--accent); font-weight:700; }
.line.inst { font-size:16px; color:var(--muted); margin-top:6px; }
.q-target { font-weight:700; border-bottom:2px solid var(--accent); padding:0 2px; }
.blank.target { border-style:solid; border-width:2px; background:var(--accent); color:#fff; }
.blank { display:inline-block; min-width:2.6em; padding:0 .5em; border-radius:9px; border:1.5px dashed var(--accent); background:var(--accent-soft); color:var(--accent); font-weight:700; line-height:1.5; }
.ans { font-weight:700; color:var(--accent); background:var(--accent-soft); border-radius:7px; padding:0 .28em; }
.explain { display:inline-block; max-width:640px; margin:16px auto 0; font-size:16.5px; line-height:1.75; color:var(--ink); background:var(--accent-soft); border-left:4px solid var(--accent); border-radius:12px; padding:10px 18px; text-align:center; }
.options { margin:18px auto 0; }
.options .opt { display:block; width:100%; max-width:480px; margin:9px auto; padding:8px 18px; font:inherit; font-size:21px; color:var(--ink); background:var(--panel); border:1.5px solid var(--line); border-radius:12px; cursor:pointer; transition:background .15s, border-color .15s; }
.options .opt:hover:not(:disabled) { border-color:var(--accent); background:var(--accent-soft); }
.options .opt:disabled { cursor:default; opacity:.9; }
.options .opt.correct { border-color:#1f8a4c; background:#e2f4e8; color:#145c32; font-weight:700; }
.options .opt.wrong { border-color:#c0392b; background:#fbe5e2; color:#8e1f14; }
.answer { display:inline-block; font-size:20px; font-weight:700; color:var(--ok); background:var(--ok-soft); border-radius:999px; padding:4px 20px; margin-top:6px; }
.full { font-size:19px; color:var(--muted); margin-top:10px; }
.feedback { margin-top:12px; font-size:17px; font-weight:600; min-height:1.2em; }
.feedback.ok { color:var(--ok); }
.feedback.no { color:var(--bad); }
.typebox { display:flex; flex-direction:column; align-items:center; gap:10px; max-width:480px; margin:18px auto 0; }
.typefield { width:100%; }
input#typeans { display:block; width:100%; font:inherit; font-size:24px; text-align:center; padding:9px 14px; color:var(--ink); background:var(--panel); border:1.5px solid var(--line); border-radius:12px; outline:none; }
input#typeans:focus { border-color:var(--accent); box-shadow:0 0 0 3px var(--accent-soft); }
.typehint { font-size:13.5px; color:var(--muted); margin-top:10px; }
.romaji { font-size:16px; color:var(--muted); font-style:italic; letter-spacing:.02em; margin:-4px 0 8px; }
.answer-block .romaji { margin-top:10px; margin-bottom:2px; }
.answer-block { margin-top:4px; }
.nightMode .card, .nightMode.card, .night_mode .card, .night_mode.card, body.nightMode, body.night_mode, html.nightMode .card, html.night_mode .card, .night-mode .card, .night-mode.card,
html.mn-dark .card, html.mn-dark .mn, .mn-dark .card, .mn-dark .mn, html[data-bs-theme="dark"] .card, html[data-bs-theme="dark"] .mn {
  --bg:#191b20; --panel:#23262d; --ink:#ece8df; --muted:#a8a294; --line:#3a3e48;
  --teal:#8fd6cd; --teal-soft:#1e2f2e; --ok:#7fd0a0; --ok-soft:#1e2f26; --bad:#f19a90; --bad-soft:#3a2020;
  --shadow:0 2px 12px rgba(0,0,0,.35);
}
.nightMode .options .opt.correct, .night_mode .options .opt.correct, .night-mode .options .opt.correct { border-color:#5fbf8a; background:#1d3327; color:#a6e6c0; }
.nightMode .options .opt.wrong, .night_mode .options .opt.wrong, .night-mode .options .opt.wrong { border-color:#e07065; background:#3a2020; color:#f3b1a8; }

@media (max-width: 560px) {
  .card { padding:10px 8px 22px; font-size:20px; }
  .mn { padding:18px 12px 22px; border-radius:16px; }
  .term { font-size:36px; }
  .meaning { font-size:23px; }
  .meaning.big { font-size:28px; }
  .reading { font-size:17px; padding:2px 12px; }
  .en { font-size:15px; }
  .chip { font-size:11px; padding:2px 11px; margin-bottom:12px; }
  .pattern { font-size:22px; }
  .pattern.small { font-size:16px; }
  .abbr-legend { font-size:11.5px; }
  .rule p { font-size:17px; line-height:1.85; }
  .sentence { font-size:23px; line-height:2.1; }
  .prompt-block .line, .answer-block .line { font-size:21px; line-height:2.05; }
  .line.id { font-size:14.5px !important; }
  .options .opt { font-size:19px; padding:8px 12px; }
  .answer { font-size:18px; padding:3px 14px; }
  .full { font-size:17px; }
  .examples .jp, .examples .reply { font-size:19px; line-height:1.95; }
  .examples .id { font-size:14.5px; }
  .explain { font-size:15.5px; padding:9px 12px; }
  .note { font-size:14.5px; padding:7px 12px; }
  .tables table { font-size:15px; }
  .tables th, .tables td { padding:5px 8px; }
  input#typeans { font-size:21px !important; padding:8px 10px; }
  .typehint { font-size:12.5px; }
  .feedback { font-size:15.5px; }
}
@media (max-width: 380px) {
  .term { font-size:32px; }
  .meaning.big { font-size:25px; }
  .sentence { font-size:21px; }
  .prompt-block .line, .answer-block .line { font-size:19px; }
}
"""


def did(name):
    h = hashlib.sha256(name.encode("utf-8")).digest()
    return int.from_bytes(h[:8], "big") & 0x7FFFFFFFFFFFFFFF


def guid_for(key):
    return genanki.guid_for("minna11-20", key)


# ---------------- text helpers ----------------
PLACEHOLDER_LABELS = (r"Kata Keterangan Bilangan(?:\s*\([^)]*\))?"
                      r"|Kata Bantu Bilangan(?:\s*\([^)]*\))?"
                      r"|Kata Kerja(?:₁|₂|₃)?(?: Transitif)?"
                      r"|Kata Benda(?:₁|₂)?(?:\s*\([^)]*\))?"
                      r"|Kata Sifat|Kata Tanya|Kata Keterangan")
ABBR_DEFS = [("KB", "Kata Benda"), ("KS", "Kata Sifat"), ("KK", "Kata Kerja"),
             ("KT", "Kata Tanya"), ("KKet", "Kata Keterangan"), ("KBil", "Kata Bantu Bilangan")]


def abbr_role_label(label):
    """Abbreviate a grammar role label: Kata Benda₁ -> KB₁, Kata Kerja Transitif -> KK Transitif."""
    out = label
    for full, abbr in (("Kata Keterangan Bilangan", "KKet Bilangan"),
                       ("Kata Bantu Bilangan", "KBil"),
                       ("Kata Kerja Transitif", "KK Transitif"),
                       ("Kata Keterangan", "KKet"),
                       ("Kata Benda", "KB"),
                       ("Kata Sifat", "KS"),
                       ("Kata Kerja", "KK"),
                       ("Kata Tanya", "KT")):
        out = out.replace(full, abbr)
    return out


def bracket_terms_md(text, title=False):
    """Wrap + abbreviate grammar role labels in square brackets, e.g.
    Kata Benda₁ -> [KB₁], Kata Sifat -> [KS], Kata Kerja -> [KK].
    Labels already inside pre-existing [...] are abbreviated in place; in pattern
    titles standalone 'tempat'/'Tempat' placeholders are wrapped too."""
    def _inside(m):
        inner = m.group(1)
        return "[" + re.sub(PLACEHOLDER_LABELS, lambda mm: abbr_role_label(mm.group(0)), inner) + "]"
    text = re.sub(r"\[([^\[\]]+)\]", _inside, text)
    labels = PLACEHOLDER_LABELS + ("|Tempat|tempat" if title else "")
    pat = re.compile(r"(" + labels + r")")
    return pat.sub(lambda m: f"[{abbr_role_label(m.group(1))}]", text)


def abbr_used(text):
    """Return ordered (abbr, meaning) pairs used inside [...] in rendered HTML."""
    out = []
    for abbr, meaning in ABBR_DEFS:
        if re.search(r"\[" + re.escape(abbr) + r"(?![A-Za-z])", text):
            out.append((abbr, meaning))
    return out


def abbr_legend_html(used):
    if not used:
        return ""
    return '<div class="abbr-legend">' + " · ".join(f"{a} = {b}" for a, b in used) + "</div>"


_KATA = {c: c - 0x60 for c in range(0x30A1, 0x30F7)}
_VOWEL = {}
for _chars, _v in (("あかさたなはまやらわがざだばぱぁゃゎ", "あ"), ("いきしちにひみりぎじぢびぴぃ", "い"),
                   ("うくすつぬふむゆるぐずづぶぷぅゅゔ", "う"), ("えけせてねへめれげぜでべぺぇ", "え"),
                   ("おこそとのほもよろをごぞどぼぽぉょ", "お")):
    for _c in _chars:
        _VOWEL[_c] = _v
_PUNCT_RE = re.compile(r"[\s\u3000\[\]（）()【】「」『』、。，．,.!?！？・〜～~―\-–—…:：;；\"']")
KANA_ONLY_RE = re.compile(r"^[ぁ-ゖ]+$")
KANJI_RUN_RE = re.compile(r"(?:[\u4e00-\u9fff々]+|[0-9]+)\(([\u3041-\u309f\u30a0-\u30ffー]+)\)")


def norm_kana(s):
    """Normalize kana: katakana->hiragana, expand ー, drop punctuation/spaces."""
    s = "".join(chr(_KATA.get(ord(c), ord(c))) for c in s)
    out = []
    for ch in s:
        if ch == "ー" and out:
            out.append(_VOWEL.get(out[-1], ""))
        else:
            out.append(ch)
    return _PUNCT_RE.sub("", "".join(out))


def blank_to_variants(blank):
    """Variants for a cloze blank in md notation."""
    if "じゃ(では)" in blank:
        return [blank.replace("じゃ(では)", "じゃ"), blank.replace("じゃ(では)", "では")]
    return [KANJI_RUN_RE.sub(lambda m: m.group(1), blank)]


def latihan_accepted_for_blank(blank):
    acc = []
    for v in blank_to_variants(blank):
        nv = norm_kana(v)
        if nv:
            acc.append(nv)
    # pronunciation alternates for particles typed in romaji (wa/e/o)
    for nv in list(acc):
        if "は" in nv:
            acc.append(nv.replace("は", "わ"))
        if "へ" in nv:
            acc.append(nv.replace("へ", "え"))
        if "を" in nv:
            acc.append(nv.replace("を", "お"))
    return sorted(set(acc))


# Click-to-reveal furigana: hidden by default (JS adds .furi-hidden to .mn),
# a click on any <ruby> toggles .show-rt on it. Without JS, furigana stay visible.
FURIGANA_JS = """
(function(){
  var h = document.documentElement, b = document.body;
  var dark = h.classList.contains('night-mode') || h.classList.contains('nightMode') || h.classList.contains('night_mode')
    || h.getAttribute('data-bs-theme') === 'dark'
    || (b && (b.classList.contains('nightMode') || b.classList.contains('night_mode') || b.classList.contains('night-mode')));
  if (dark) h.classList.add('mn-dark'); else h.classList.remove('mn-dark');
  var roots = document.querySelectorAll('.mn');
  for (var i = 0; i < roots.length; i++) roots[i].classList.add('furi-hidden');
  if (!window.__minnaFuriClick) {
    window.__minnaFuriClick = function(e){
      var el = e.target;
      while (el && el !== document) {
        if (el.tagName && el.tagName.toLowerCase() === 'ruby') { el.classList.toggle('show-rt'); return; }
        el = el.parentNode;
      }
    };
    document.addEventListener('click', window.__minnaFuriClick);
  }
})();
"""
FURIGANA_BLOCK = "\n<script>" + FURIGANA_JS + "</script>"


def furi(s):
    s = s.rstrip()
    if s.endswith("</div>"):
        return s[:-6] + FURIGANA_BLOCK + "\n</div>"
    return s + FURIGANA_BLOCK


# ---------------- models ----------------
VOCAB_FIELDS = ["Term", "Reading", "MeaningID", "MeaningEN", "Note", "Hint", "Kanji", "Lesson", "Section", "SourceRow"]

VOCAB_Q1 = """<div class="mn cat-kosakata">
<div class="chip">{{Lesson}} · {{Section}}</div>
<div class="term">{{Term}}</div>
</div>"""
VOCAB_A1 = """<div class="mn cat-kosakata">
<div class="chip">{{Lesson}} · {{Section}}</div>
<div class="term">{{Term}}</div>
<hr id=answer>
<div class="reading">{{Reading}}</div>
<div class="meaning">{{MeaningID}}{{#Hint}} <span class="hint">({{Hint}})</span>{{/Hint}}</div>
<div class="en">{{MeaningEN}}</div>
{{#Note}}<div class="note">{{Note}}</div>{{/Note}}
</div>"""
VOCAB_Q2 = """<div class="mn cat-kosakata">
<div class="chip">{{Lesson}} · {{Section}}</div>
<div class="meaning big">{{MeaningID}}{{#Hint}} <span class="hint">({{Hint}})</span>{{/Hint}}</div>
<div class="en">{{MeaningEN}}</div>
</div>"""
VOCAB_A2 = """<div class="mn cat-kosakata">
<div class="chip">{{Lesson}} · {{Section}}</div>
<div class="meaning big">{{MeaningID}}{{#Hint}} <span class="hint">({{Hint}})</span>{{/Hint}}</div>
<div class="en">{{MeaningEN}}</div>
<hr id=answer>
<div class="term">{{Term}}</div>
<div class="reading">{{Reading}}</div>
{{#Note}}<div class="note">{{Note}}</div>{{/Note}}
</div>"""

MODEL_VOCAB = genanki.Model(did("model:kosakata-dua-arah"), "Minna Kosakata (2 arah)", fields=[{'name': f} for f in VOCAB_FIELDS], templates=[
    {"name": "JP → ID", "qfmt": furi(VOCAB_Q1), "afmt": furi(VOCAB_A1)},
    {"name": "ID → JP", "qfmt": furi(VOCAB_Q2), "afmt": furi(VOCAB_A2)},
], css=CSS)
MODEL_VOCAB1 = genanki.Model(did("model:kosakata-satu-arah"), "Minna Kosakata (JP → ID)", fields=[{'name': f} for f in VOCAB_FIELDS], templates=[
    {"name": "JP → ID", "qfmt": furi(VOCAB_Q1), "afmt": furi(VOCAB_A1)},
], css=CSS)

POLA_FIELDS = ["Lesson", "PolaNo", "Title", "Rule", "Tables", "Examples", "Note"]
POLA_Q = """<div class="mn cat-grammar">
<div class="chip">{{Lesson}} · {{PolaNo}}</div>
<div class="pattern">{{Title}}</div>
<div class="prompt">Jelaskan aturan pola ini dan berikan contohnya.</div>
</div>"""
POLA_A = """<div class="mn cat-grammar">
<div class="chip">{{Lesson}} · {{PolaNo}}</div>
<div class="pattern">{{Title}}</div>
<div class="prompt">Jelaskan aturan pola ini dan berikan contohnya.</div>
<hr id=answer>
<div class="rule">{{Rule}}</div>
{{#Tables}}<div class="tables">{{Tables}}</div>{{/Tables}}
{{#Examples}}<div class="examples">{{Examples}}</div>{{/Examples}}
{{#Note}}<div class="note">{{Note}}</div>{{/Note}}
</div>"""
MODEL_POLA = genanki.Model(did("model:grammar-pola"), "Minna Grammar — Pola", fields=[{'name': f} for f in POLA_FIELDS], templates=[
    {"name": "Pola", "qfmt": furi(POLA_Q), "afmt": furi(POLA_A)}], css=CSS)

JLPT_FIELDS = ["Lesson", "Variant", "Ref", "Question", "Options", "Answer", "AnswerText", "Full", "Explanation"]
JLPT_JS = """
(function(){
  window.__jlptPick = function(btn){
    var keyEl = document.getElementById('answer-key');
    var key = keyEl ? (keyEl.textContent || '').trim().charAt(0) : '';
    var opts = document.querySelectorAll('.mn .options .opt');
    var picked = (btn.getAttribute('data-letter') || '').charAt(0);
    var fb = document.getElementById('jlpt-feedback');
    for (var i = 0; i < opts.length; i++) {
      var o = opts[i];
      o.disabled = true;
      o.classList.remove('correct', 'wrong');
      if (o.getAttribute('data-letter') === key) o.classList.add('correct');
    }
    if (picked === key) { btn.classList.add('correct'); if (fb) { fb.textContent = '\\u2713 Benar!'; fb.className = 'feedback ok'; } }
    else { btn.classList.add('wrong'); if (fb) { fb.textContent = '\\u2717 Belum tepat. Jawaban benar ditandai hijau.'; fb.className = 'feedback no'; } }
  };
})();
"""
JLPT_FRONT_INNER = """<div class="chip">{{Lesson}} · Simulasi JLPT · {{Variant}}</div>
<div class="sentence">{{Question}}</div>
<div class="options">{{Options}}</div>
<div id="answer-key" style="display:none">{{Answer}}</div>
<div id="jlpt-feedback" class="feedback"></div>
<script>""" + JLPT_JS + """</script>"""
JLPT_Q = '<div class="mn cat-jlpt">\n' + JLPT_FRONT_INNER + '\n</div>'
JLPT_A = ('<div class="mn cat-jlpt">\n' + JLPT_FRONT_INNER +
          '\n<hr id=answer>\n<div class="answer">Jawaban: {{Answer}} — {{AnswerText}}</div>\n'
          '<div class="full">{{Full}}</div>\n<div class="explain">{{Explanation}}</div>\n</div>')
MODEL_JLPT = genanki.Model(did("model:jlpt-simulasi"), "Minna JLPT Simulasi", fields=[{'name': f} for f in JLPT_FIELDS], templates=[
    {"name": "Simulasi JLPT", "qfmt": furi(JLPT_Q), "afmt": furi(JLPT_A)}], css=CSS)

LATIHAN_FIELDS = ["Lesson", "Kind", "Meta", "Front", "Back", "Accepted", "Typed"]
LATIHAN_FRONT_INNER = """<div class="chip">{{Lesson}} · {{Kind}}</div>
<div class="prompt-block">{{Front}}</div>
<div class="typebox">
<div class="typefield">{{type:Typed}}</div>
</div>
<div class="typehint">Bisa ditulis dalam hiragana, katakana, atau romaji.</div>"""
LATIHAN_Q = '<div class="mn cat-latihan">\n' + LATIHAN_FRONT_INNER + '\n</div>'
LATIHAN_A = """<div class="mn cat-latihan">
<div class="chip">{{Lesson}} · {{Kind}}</div>
{{#Meta}}<div class="pattern small">{{Meta}}</div>{{/Meta}}
<div class="prompt-block">{{Front}}</div>
<hr id=answer>
<div class="answer-block">{{Back}}</div>
</div>"""
MODEL_LATIHAN = genanki.Model(did("model:latihan-typein"), "Minna Latihan (Type-in)", fields=[{'name': f} for f in LATIHAN_FIELDS], templates=[
    {"name": "Type-in", "qfmt": furi(LATIHAN_Q), "afmt": furi(LATIHAN_A)}], css=CSS)

MODELS = {"kosakata": (MODEL_VOCAB, VOCAB_FIELDS), "kosakata1": (MODEL_VOCAB1, VOCAB_FIELDS), "pola": (MODEL_POLA, POLA_FIELDS),
          "jlpt": (MODEL_JLPT, JLPT_FIELDS), "latihan": (MODEL_LATIHAN, LATIHAN_FIELDS)}



_JP_CHAR_RE = re.compile(r"[\u3041-\u30ff\u4e00-\u9fff]")


def clean_example_line(raw):
    """Return (clean_text, cls) for an example line. A leading '……' is the book's
    reply marker: drop it and mark the line as a reply (arrow via CSS). Lines
    without Japanese characters are Indonesian translations (class id)."""
    raw = raw.strip()
    is_reply = raw.startswith("……")
    c = raw[2:].strip() if is_reply else raw
    has_jp = _JP_CHAR_RE.search(c) is not None
    cls = "line"
    if is_reply and has_jp:
        cls += " reply"
    if not has_jp:
        cls += " id"
    return c, cls


def format_dialogue_html(md_text, ans_span=None):
    """Split 'Q……A' into <div class="line">Q</div><div class="line reply">A</div>."""
    parts = [p.strip() for p in md_text.split("……") if p.strip()]
    out = []
    for k, p in enumerate(parts):
        html = to_ruby_html(p)
        if ans_span is not None:
            html = html.replace("＿＿", ans_span)
        cls = "line reply" if k > 0 else "line"
        out.append(f'<div class="{cls}">{html}</div>')
    return "".join(out)


def render_lines_html(lines):
    return "".join(f'<div class="line">{to_ruby_html(l)}</div>' for l in lines)


def render_table_html(tbl):
    counter_tbl = bool(tbl["header"]) and tbl["header"][0] == "Kata Bantu Bilangan"

    def cell_md(c):
        c = bracket_terms_md(c)
        if counter_tbl:
            # rendertime furigana for kanji cited in the book's Keterangan notes
            c = c.replace("(1人)", "(1人(ひとり))").replace("(2人)", "(2人(ふたり))").replace("4人", "4人(よにん)").replace("1日", "1日(いちにち)")
        return c

    out = ["<table>"]
    out.append("<tr>" + "".join(f"<th>{to_ruby_html(cell_md(c))}</th>" for c in tbl["header"]) + "</tr>")
    for r in tbl["rows"]:
        out.append("<tr>" + "".join(f"<td>{to_ruby_html(cell_md(c))}</td>" for c in r) + "</tr>")
    out.append("</table>")
    return "".join(out)


def render_rule_html(g):
    parts = []
    seen_numbered = False
    for b in g["body"]:
        t = b["text"].strip()
        if not t:
            continue
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        # render-time furigana for the single bare kanji in grammar prose (Pel. 4 §1: 分 read ふん)
        t = t.replace("di depan 分,", "di depan 分(ふん),")
        t = bracket_terms_md(t)
        # short separator line between numbered sub-points (1) 2) 3) ...)
        if re.match(r"^\d+\)", t):
            if seen_numbered:
                parts.append('<hr class="rule-sep">')
            seen_numbered = True
        parts.append(f"<p>{to_ruby_html(t)}</p>")
    return "".join(parts)


def example_lines(ex):
    return [ex["jp_md"]] + ex["rest"]


def render_examples_html(g, limit=2):
    out = []
    for ex in g["examples"][:limit]:
        jp = f'<div class="jp">{to_ruby_html(ex["no"])} {to_ruby_html(ex["jp_md"])}</div>'
        bits = []
        for l in ex["rest"]:
            c, cls = clean_example_line(l)
            if cls.endswith("id"):
                bits.append(f'<div class="id">{to_ruby_html(c)}</div>')
            elif "reply" in cls:
                bits.append(f'<div class="reply">{to_ruby_html(c)}</div>')
            else:
                bits.append(f'<div class="jp">{to_ruby_html(c)}</div>')
        out.append(f'<div class="ex">{jp}{"".join(bits)}</div>')
    return "".join(out)


def build_cloze_fields(lesson, g, spec):
    ex = g["examples"][spec["ex"]]
    raw_lines = example_lines(ex)
    cleaned = [clean_example_line(l) for l in raw_lines]
    blank = spec["blank"]
    hit = None
    for idx, (text, cls) in enumerate(cleaned):
        pos = text.find(blank)
        if pos >= 0:
            hit = (idx, pos)
            break
    if hit is None:
        raise ValueError(f"L{lesson} §{g['num']}: blank {blank!r} not found in example {spec['ex']}: {raw_lines}")
    idx, pos = hit
    text, cls = cleaned[idx]
    before_raw, after_raw = text[:pos], text[pos + len(blank):]
    blank_span = '<span class="blank">［ ］</span>'
    ans_span = f'<span class="ans">{ruby_keep(blank)}</span>'

    def line_variant(i, span):
        text_i, cls_i = cleaned[i]
        if i == idx:
            return f'<div class="{cls_i}">{ruby_keep(before_raw)}{span}{ruby_keep(after_raw)}</div>'
        return f'<div class="{cls_i}">{ruby_keep(text_i)}</div>'

    front = "".join(line_variant(i, blank_span) for i in range(0, idx + 1))
    back = "".join(line_variant(i, ans_span) for i in range(len(cleaned)))
    return front, back


def mask_answer_text(text, acc):
    """Hide the accepted kana answer wherever it appears inside the Indonesian prompt
    (e.g. usage notes containing the reading) -> replace with ellipsis."""
    out = text
    forms = set()
    for a in acc:
        if not a:
            continue
        forms.add(a)
        forms.add("".join(chr(ord(c) + 0x60) if "\u3041" <= c <= "\u3096" else c for c in a))
    for form in sorted(forms, key=len, reverse=True):
        # tolerate optional spaces inside the reading (e.g. あの ひと vs あのひと)
        pat = re.compile(r"\s*".join(re.escape(ch) for ch in form))
        out = pat.sub("…", out)
    return out


def _split_top(text, sep):
    parts, cur, depth = [], "", 0
    for ch in text:
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth = max(0, depth - 1)
        if ch == sep and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def _fmt_pattern_segment(seg):
    tokens, cur, depth = [], "", 0
    for ch in seg:
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth = max(0, depth - 1)
        if ch == " " and depth == 0:
            if cur:
                tokens.append(cur)
                cur = ""
        else:
            cur += ch
    if cur:
        tokens.append(cur)
    if not tokens:
        return seg

    def is_jp(tok):
        outside = re.sub(r"\[[^\]]*\]", "", tok)
        if re.search(r"[A-Za-z]", outside):
            return False
        if tok.startswith("("):
            return False
        return True

    out = tokens[0]
    for a, b in zip(tokens, tokens[1:]):
        join = is_jp(a) and is_jp(b) and (a.endswith("]") or b.startswith("["))
        out += (" + " if join else " ") + b
    return out


def plus_pattern_md(text):
    """Add ' + ' around bracketed placeholder groups in pattern titles, e.g.
    '[Kata Benda (waktu)] に [Kata Kerja]' -> '[Kata Benda (waktu)] + に + [Kata Kerja]'."""
    if "[" not in text:
        return text
    return "／".join(_fmt_pattern_segment(part.strip()) for part in _split_top(text, "／"))


def bracket_title(g):
    return to_ruby_html(plus_pattern_md(bracket_terms_md(g["title_md"], title=True)))



def ruby_keep(s):
    """Like to_ruby_html but keeps leading/trailing spaces (needed when joining sentence fragments)."""
    s = RE_RUBY_DIGIT.sub(lambda m: f"<ruby>{m.group(1)}<rt>{m.group(2)}</rt></ruby>", s)
    return RE_RUBY.sub(lambda m: f"<ruby>{m.group(1)}<rt>{m.group(2)}</rt></ruby>", s)


def render_hyoki_sentence(sentence_md):
    """Convert '... [[target]] ...' to html with <span class="q-target"> and return (html, target_md)."""
    parts = re.split(r"\[\[(.+?)\]\]", sentence_md)
    html, target = "", ""
    for idx, part in enumerate(parts):
        if idx % 2 == 0:
            html += ruby_keep(part)
        else:
            target = part
            html += f'<span class="q-target">{ruby_keep(part)}</span>'
    return html, target


def render_bunpou2(sentence_md, opts_md, seq, star):
    """Star ordering: sentence has four ＿＿ blanks; star (0..3) marks the target blank (shown as ？);
    seq = option indices in blank order. Answer = opts[seq[star]]."""
    parts = sentence_md.split("＿＿")
    if len(parts) != 5:
        raise ValueError(f"bunpou2 sentence needs 4 blanks: {sentence_md!r}")
    if star not in (0, 1, 2, 3):
        raise ValueError(f"bunpou2 star index out of range: {star!r}")
    q = ""
    for k in range(4):
        span = '<span class="blank target">？</span>' if k == star else '<span class="blank">＿</span>'
        q += ruby_keep(parts[k]) + span
    q += ruby_keep(parts[4])
    full = ""
    for k in range(4):
        frag = ruby_keep(opts_md[seq[k]])
        if k == star:
            frag = f'<span class="ans">{frag}</span>'
        full += ruby_keep(parts[k]) + frag
    full += ruby_keep(parts[4])
    return f'<div class="line">{q}</div>', f'<div class="line">{full}</div>', seq[star]



# ---------------- kana -> romaji (Hepburn / wapuro style) ----------------
_R_HIRA = {
 "あ":"a","い":"i","う":"u","え":"e","お":"o",
 "か":"ka","き":"ki","く":"ku","け":"ke","こ":"ko",
 "さ":"sa","し":"shi","す":"su","せ":"se","そ":"so",
 "た":"ta","ち":"chi","つ":"tsu","て":"te","と":"to",
 "な":"na","に":"ni","ぬ":"nu","ね":"ne","の":"no",
 "は":"ha","ひ":"hi","ふ":"fu","へ":"he","ほ":"ho",
 "ま":"ma","み":"mi","む":"mu","め":"me","も":"mo",
 "や":"ya","ゆ":"yu","よ":"yo",
 "ら":"ra","り":"ri","る":"ru","れ":"re","ろ":"ro",
 "わ":"wa","を":"wo","ん":"n",
 "が":"ga","ぎ":"gi","ぐ":"gu","げ":"ge","ご":"go",
 "ざ":"za","じ":"ji","ず":"zu","ぜ":"ze","ぞ":"zo",
 "だ":"da","ぢ":"ji","づ":"zu","で":"de","ど":"do",
 "ば":"ba","び":"bi","ぶ":"bu","べ":"be","ぼ":"bo",
 "ぱ":"pa","ぴ":"pi","ぷ":"pu","ぺ":"pe","ぽ":"po",
 "ゔ":"vu","ゃ":"ya","ゅ":"yu","ょ":"yo","ぁ":"a","ぃ":"i","ぅ":"u","ぇ":"e","ぉ":"o","ゎ":"wa",
}
_R_DIG = {
 "きゃ":"kya","きゅ":"kyu","きょ":"kyo","しゃ":"sha","しゅ":"shu","しょ":"sho",
 "ちゃ":"cha","ちゅ":"chu","ちょ":"cho","にゃ":"nya","にゅ":"nyu","にょ":"nyo",
 "ひゃ":"hya","ひゅ":"hyu","ひょ":"hyo","みゃ":"mya","みゅ":"myu","みょ":"myo",
 "りゃ":"rya","りゅ":"ryu","りょ":"ryo","ぎゃ":"gya","ぎゅ":"gyu","ぎょ":"gyo",
 "じゃ":"ja","じゅ":"ju","じょ":"jo","びゃ":"bya","びゅ":"byu","びょ":"byo",
 "ぴゃ":"pya","ぴゅ":"pyu","ぴょ":"pyo",
 "ふぁ":"fa","ふぃ":"fi","ふぇ":"fe","ふぉ":"fo","てぃ":"ti","でぃ":"di",
 "うぃ":"wi","うぇ":"we","うぉ":"wo","しぇ":"she","じぇ":"je","ちぇ":"che",
 "ゔぁ":"va","ゔぃ":"vi","ゔぇ":"ve","ゔぉ":"vo","ゔゅ":"vyu",
}

def kana_to_romaji(s):
    """Convert kana (hiragana/katakana) to Hepburn/wapuro-style romaji.
    Long vowels follow wapuro spelling (おう→ou, ー repeats the vowel)."""
    hira = "".join(chr(ord(c) - 0x60) if 0x30A1 <= ord(c) <= 0x30F6 else c for c in s)
    out, i, n = [], 0, len(hira)
    while i < n:
        c = hira[i]
        if c == "っ":
            step, nxt = 0, None
            if i + 2 < n and hira[i + 1:i + 3] in _R_DIG:
                nxt, step = _R_DIG[hira[i + 1:i + 3]], 2
            elif i + 1 < n and hira[i + 1] in _R_HIRA and hira[i + 1] not in "ゃゅょ":
                nxt, step = _R_HIRA[hira[i + 1]], 1
            if nxt:
                out.append(("t" + nxt) if nxt.startswith("ch") else nxt[0] + nxt)
            i += 1 + step
            continue
        if c == "ー":
            for ch in reversed("".join(out)):
                if ch in "aiueo":
                    out.append(ch)
                    break
            i += 1
            continue
        if i + 1 < n and hira[i:i + 2] in _R_DIG:
            out.append(_R_DIG[hira[i:i + 2]]); i += 2; continue
        if c in _R_HIRA:
            out.append(_R_HIRA[c]); i += 1; continue
        out.append(c); i += 1
    res = "".join(out)
    for a, b in (("。", "."), ("、", ", "), ("？", "?"), ("！", "!"), ("・", ", "),
                 ("…", "..."), ("～", "~"), ("―", "-"), ("「", "\""), ("」", "\"")):
        res = res.replace(a, b)
    res = res.replace("[", "(").replace("]", ")")
    res = re.sub(r"\s+", " ", res)
    res = re.sub(r"\s+([.,?!])", r"\1", res)
    return res.strip()


def blank_romaji(blank):
    """Romaji for a cloze blank (expands 漢字(かな), keeps spaces)."""
    b = blank
    if "じゃ(では)" in b:
        b = b.replace("じゃ(では)", "じゃ")
    b = re.sub(r"(?:[\u4e00-\u9fff々]+|[0-9]+)\(([\u3041-\u309f\u30a0-\u30ffー]+)\)", r"\1", b)
    b = b.replace("[", "").replace("]", "")
    return kana_to_romaji(b).strip()



def place_answer(opts, ans, target):
    """Move the correct option to index `target` (0=A..3=D), keeping the other
    options in their relative order. Returns (new_opts, new_ans_index)."""
    correct = opts[ans]
    rest = [o for j, o in enumerate(opts) if j != ans]
    return rest[:target] + [correct] + rest[target:], target


def main():
    os.makedirs(CSVDIR, exist_ok=True)
    lessons = {}
    for path in sorted(glob.glob(os.path.join(DATA, "lessons-*.json"))):
        d = json.load(open(path, encoding="utf-8"))
        lessons[d["lesson"]] = d

    notes = []
    problems = []

    for n in LESSONS:
        d = lessons[n]
        vocab = d["vocab"]
        if len(vocab) != len(EN[n]):
            raise SystemExit(f"EN gloss count mismatch L{n}: {len(vocab)} vs {len(EN[n])}")

        # ---- vocab notes ----
        for v, en in zip(vocab, EN[n]):
            tags = [f"pelajaran-{n:02d}", v["section"], "derived-en"]
            if v["table"] and v["table"] not in ("I-main", "練習 C", "会話"):
                tags.append("referensi")
            if v.get("derived_note"):
                tags.append("derived")
            if v.get("hint"):
                tags.append("hint")
            model_key = "kosakata" if v["direction"] == "both" else "kosakata1"
            fields = [v["term"], v["reading"], v["meaning_id"], en, v["note"], v.get("hint", ""), v["kanji"], f"Pelajaran {n:02d}", v["table"], str(v["src_line"])]
            notes.append({
                "guid": guid_for(f"vocab-{v['id']}"), "model": model_key, "fields": fields, "tags": tags,
                "deck": f"{ROOT_DECK_NAME}::Pelajaran {n:02d}::Kosakata", "kind": "vocab", "lesson": n, "key": f"vocab-{v['id']}",
                "cards": 2 if model_key == "kosakata" else 1, "direction": v["direction"], "src_term": v["src_term"], "src_line": v["src_line"],
            })
            # ---- Latihan Kosakata (type-in, only two-way notes with a clean kana reading) ----
            if v["direction"] == "both" and not any(ch in v["reading"] for ch in "[～―／"):
                acc = norm_kana(v["reading"].split(" (")[0])
                if acc and KANA_ONLY_RE.match(acc):
                    hint_html = f' <span class="hint">({v["hint"]})</span>' if v.get("hint") else ""
                    prompt_id = mask_answer_text(v["meaning_id"], [acc])
                    lat_front = f'<div class="meaning big">{prompt_id}{hint_html}</div><div class="en">{en}</div>'
                    romaji_k = kana_to_romaji(re.sub(r"[\s\u3000]", " ", v["reading"]).strip())
                    lat_back = f'<div class="term">{v["term"]}</div><div class="reading">{v["reading"]}</div><div class="romaji">Romaji: {romaji_k}</div><div class="meaning">{v["meaning_id"]}{hint_html}</div><div class="en">{en}</div>'
                    if v["note"]:
                        lat_back += f'<div class="note">{v["note"]}</div>'
                    notes.append({
                        "guid": guid_for(f"latihan-vocab-{v['id']}"), "model": "latihan",
                        "fields": [f"Pelajaran {n:02d}", "Latihan Kotoba", "", lat_front, lat_back, json.dumps([acc], ensure_ascii=False), acc],
                        "tags": [f"pelajaran-{n:02d}", "latihan", "latihan-kotoba", "derived-en"],
                        "deck": f"{ROOT_DECK_NAME}::Pelajaran {n:02d}::Latihan::Kotoba", "kind": "latihan_kosakata", "lesson": n,
                        "key": f"latihan-vocab-{v['id']}", "cards": 1, "accepted": [acc],
                    })

        # ---- grammar ----
        cloze_specs = {c["sec"]: c for c in CLOZE.get(n, [])}
        for g in d["grammar"]:
            sec = g["num"]
            title_base = bracket_title(g)
            rule_html = render_rule_html(g)
            tables_html = "".join(render_table_html(t) for t in g["tables"])
            examples_html = render_examples_html(g, limit=2)
            notes_html = "".join(f"<p>{to_ruby_html(bracket_terms_md(x['text']))}</p>" for x in g["notes"])
            # Legend for abbreviations used anywhere in the grammar card; Meta
            # (shown on Latihan Bunpou back) only needs the title's abbreviations.
            t_meta = title_base + abbr_legend_html(abbr_used(title_base))
            t_html = title_base + abbr_legend_html(abbr_used(title_base + rule_html + tables_html + notes_html))
            pola_fields = [
                f"Pelajaran {n:02d}", f"Pola {sec}", t_html, rule_html,
                tables_html,
                examples_html,
                notes_html,
            ]
            notes.append({
                "guid": guid_for(f"pola-L{n:02d}-{sec}"), "model": "pola", "fields": pola_fields,
                "tags": [f"pelajaran-{n:02d}", "grammar", "pola"],
                "deck": f"{ROOT_DECK_NAME}::Pelajaran {n:02d}::Grammar", "kind": "pola", "lesson": n, "key": f"pola-L{n:02d}-{sec}", "cards": 1,
            })
            if g["examples"]:
                if sec not in cloze_specs:
                    problems.append(f"L{n} §{sec}: has examples but no cloze spec")
                    continue
                spec = cloze_specs[sec]
                front, back = build_cloze_fields(n, g, spec)
                # ---- Latihan Grammar (type-in isian rumpang; deck Grammar sendiri hanya teori/Pola) ----
                acc_list = latihan_accepted_for_blank(spec["blank"])
                if not acc_list or any(not KANA_ONLY_RE.match(a) for a in acc_list):
                    problems.append(f"L{n} §{sec}: invalid latihan accepted answers {acc_list!r}")
                else:
                    lat_back = back + f'<div class="romaji">Romaji jawaban: {blank_romaji(spec["blank"])}</div>' + f'<div class="explain">{spec["exp"]}</div>'
                    notes.append({
                        "guid": guid_for(f"latihan-grammar-L{n:02d}-{sec}"), "model": "latihan",
                        "fields": [f"Pelajaran {n:02d}", "Latihan Bunpou", t_meta, front, lat_back, json.dumps(acc_list, ensure_ascii=False), acc_list[0]],
                        "tags": [f"pelajaran-{n:02d}", "latihan", "latihan-bunpou", "grammar"],
                        "deck": f"{ROOT_DECK_NAME}::Pelajaran {n:02d}::Latihan::Bunpou", "kind": "latihan_grammar", "lesson": n,
                        "key": f"latihan-grammar-L{n:02d}-{sec}", "cards": 1, "accepted": acc_list,
                    })
            elif (n, sec) not in NO_CLOZE_SECTIONS:
                problems.append(f"L{n} §{sec}: no examples and not in NO_CLOZE_SECTIONS")
        for sec in cloze_specs:
            if not any(g["num"] == sec for g in d["grammar"]):
                problems.append(f"L{n}: cloze spec for missing section {sec}")

        # ---- JLPT simulation: Bun no Bunpou 1 (4) + Yomi/Hyoki (2) + Bun no Bunpou 2 (2) ----
        items = JLPT.get(n, [])
        if len(items) != 4:
            problems.append(f"L{n}: JLPT Bun no Bunpou 1 items = {len(items)} (expected 4)")
        for k, it in enumerate(items, 1):
            if len(it["opts"]) != 4 or len(set(it["opts"])) != 4 or not (0 <= it["ans"] < 4):
                problems.append(f"L{n} JLPT {k}: invalid options/answer")
            letters = "ABCD"
            opts, ans_idx = place_answer(it["opts"], it["ans"], ((k - 1) + n) % 4)
            opts_html = "".join(
                f'<button type="button" class="opt" data-letter="{letters[j]}" onclick="window.__jlptPick&&window.__jlptPick(this)">{letters[j]}. {to_ruby_html(o)}</button>'
                for j, o in enumerate(opts))
            ans_text = to_ruby_html(opts[ans_idx])
            q_html = format_dialogue_html(it["q"])
            full = format_dialogue_html(it["q"], f'<span class="ans">{ans_text}</span>')
            fields = [f"Pelajaran {n:02d}", "Bun no Bunpou 1", f"Pola {it['ref']}", q_html, opts_html, letters[ans_idx], ans_text, full, it["exp"]]
            notes.append({
                "guid": guid_for(f"jlpt-L{n:02d}-{k}"), "model": "jlpt", "fields": fields,
                "tags": [f"pelajaran-{n:02d}", "jlpt", "derived", "bunpou1"],
                "deck": f"{ROOT_DECK_NAME}::Pelajaran {n:02d}::Simulasi JLPT", "kind": "jlpt", "lesson": n, "key": f"jlpt-L{n:02d}-{k}", "cards": 1, "ans": ans_idx, "variant": "Bun no Bunpou 1",
            })

        hy = HYOKI.get(n, [])
        if len(hy) != 2:
            problems.append(f"L{n}: HYOKI items = {len(hy)} (expected 2)")
        for k, it in enumerate(hy, 1):
            if len(it["opts"]) != 4 or len(set(it["opts"])) != 4 or not (0 <= it["ans"] < 4):
                problems.append(f"L{n} HYOKI {k}: invalid options/answer")
                continue
            variant = "Yomi" if it["kind"] == "reading" else "Hyoki"
            letters = "ABCD"
            sent_html, target = render_hyoki_sentence(it["sentence"])
            instr = "＿＿の ことばの よみかたは どれですか。" if variant == "Yomi" else "＿＿の ことばは どう かきますか。"
            q_html = f'<div class="line">{sent_html}</div><div class="line inst">{instr}</div>'
            ans_pos = (n + (0 if it["kind"] == "reading" else 2)) % 4
            opts, ans_idx = place_answer(it["opts"], it["ans"], ans_pos)
            opts_html = "".join(
                f'<button type="button" class="opt" data-letter="{letters[j]}" onclick="window.__jlptPick&&window.__jlptPick(this)">{letters[j]}. {to_ruby_html(o)}</button>'
                for j, o in enumerate(opts))
            if variant == "Hyoki":
                # whole-word ruby works for kanji + okurigana (e.g. 静か(しずか))
                ans_text = f'<ruby>{opts[ans_idx]}<rt>{target}</rt></ruby>'
                full = f'<div class="line">{sent_html}</div><div class="line reply">{target} → {ans_text}</div>'
            else:
                ans_text = to_ruby_html(opts[ans_idx])
                full = f'<div class="line">{sent_html}</div><div class="line reply"><span class="q-target">{to_ruby_html(target)}</span> → {ans_text}</div>'
            fields = [f"Pelajaran {n:02d}", variant, "Hyoki/Yomi", q_html, opts_html, letters[ans_idx], ans_text, full, it["exp"]]
            notes.append({
                "guid": guid_for(f"jlpt-L{n:02d}-hyoki-{k}"), "model": "jlpt", "fields": fields,
                "tags": [f"pelajaran-{n:02d}", "jlpt", "derived", "hyoki-yomi", variant.lower()],
                "deck": f"{ROOT_DECK_NAME}::Pelajaran {n:02d}::Simulasi JLPT", "kind": "jlpt", "lesson": n, "key": f"jlpt-L{n:02d}-hyoki-{k}", "cards": 1, "ans": ans_idx, "variant": variant,
            })

        bp = BUNPOU2.get(n, [])
        if len(bp) != 2:
            problems.append(f"L{n}: BUNPOU2 items = {len(bp)} (expected 2)")
        for k, it in enumerate(bp, 1):
            seq = it["seq"]
            star = it.get("star", 2)
            if len(it["opts"]) != 4 or len(set(it["opts"])) != 4 or sorted(seq) != [0, 1, 2, 3] or star not in (0, 1, 2, 3):
                problems.append(f"L{n} BUNPOU2 {k}: invalid options/sequence/star")
                continue
            letters = "ABCD"
            # Balance answer letters across the deck (5 each A-D) by permuting display
            # order while remapping seq; star position (blank) is unchanged.
            ans_pos = (n + 2 * (k - 1)) % 4
            old_ans = seq[star]
            rest = [j for j in range(4) if j != old_ans]
            new_order = rest[:ans_pos] + [old_ans] + rest[ans_pos:]
            opts = [it["opts"][j] for j in new_order]
            old_to_new = {old: new for new, old in enumerate(new_order)}
            seq = [old_to_new[j] for j in seq]
            try:
                q_html, full_html, ans_idx = render_bunpou2(it["sentence"], opts, seq, star)
            except ValueError as e:
                problems.append(f"L{n} BUNPOU2 {k}: {e}")
                continue
            opts_html = "".join(
                f'<button type="button" class="opt" data-letter="{letters[j]}" onclick="window.__jlptPick&&window.__jlptPick(this)">{letters[j]}. {to_ruby_html(o)}</button>'
                for j, o in enumerate(opts))
            ans_text = to_ruby_html(opts[ans_idx])
            exp_clean = re.sub(r"\s*？ = .*$", "", it["exp"]).rstrip()
            exp_text = f"{exp_clean} ？ = {strip_ruby_md(opts[ans_idx])}."
            fields = [f"Pelajaran {n:02d}", "Bun no Bunpou 2", "Bun no Bunpou 2", q_html, opts_html, letters[ans_idx], ans_text, full_html, exp_text]
            notes.append({
                "guid": guid_for(f"jlpt-L{n:02d}-bunpou2-{k}"), "model": "jlpt", "fields": fields,
                "tags": [f"pelajaran-{n:02d}", "jlpt", "derived", "bunpou2"],
                "deck": f"{ROOT_DECK_NAME}::Pelajaran {n:02d}::Simulasi JLPT", "kind": "jlpt", "lesson": n, "key": f"jlpt-L{n:02d}-bunpou2-{k}", "cards": 1, "ans": ans_idx, "variant": "Bun no Bunpou 2",
            })

    if problems:
        print("BUILD PROBLEMS:")
        for p in problems:
            print(" -", p)
        raise SystemExit(1)

    for nt in notes:
        nt["tags"] = list(dict.fromkeys(nt["tags"]))
    with open(os.path.join(DATA, "notes.json"), "w", encoding="utf-8") as fh:
        json.dump(notes, fh, ensure_ascii=False, indent=1)

    # ---------------- CSV exports ----------------
    csv_manifest = []
    groups = {"kosakata": [], "pola": [], "jlpt": [], "latihan_kosakata": [], "latihan_grammar": []}
    for nt in notes:
        if nt["model"] in ("kosakata", "kosakata1"):
            groups["kosakata"].append(nt)
        elif nt["model"] == "latihan":
            groups["latihan_kosakata" if nt["kind"] == "latihan_kosakata" else "latihan_grammar"].append(nt)
        else:
            groups[nt["model"]].append(nt)

    def write_csv(path, model_key, rows):
        _, fields_names = MODELS[model_key]
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(fields_names + ["Tags"])
            for r in rows:
                w.writerow(r["fields"] + [" ".join(r["tags"])])
        csv_manifest.append({"file": os.path.relpath(path, EXPORT), "rows": len(rows)})

    for gname, mk in (("kosakata", "kosakata"), ("pola", "pola"), ("jlpt", "jlpt"),
                      ("latihan_kosakata", "latihan"), ("latihan_grammar", "latihan")):
        write_csv(os.path.join(CSVDIR, f"{gname}_all.csv"), mk, groups[gname])
        for n in LESSONS:
            rows = [r for r in groups[gname] if r["lesson"] == n]
            write_csv(os.path.join(CSVDIR, f"{gname}_L{n:02d}.csv"), mk, rows)

    # ---------------- genanki package ----------------
    root_deck = genanki.Deck(did(ROOT_DECK_NAME), ROOT_DECK_NAME, description="Minna no Nihongo I Lessons 11–20 · Kosakata + Bunpou + Latihan (Indonesian, furigana, derived English gloss, derived JLPT simulation).")
    deck_objs = {ROOT_DECK_NAME: root_deck}
    all_decks = [root_deck]
    for n in LESSONS:
        pel = f"{ROOT_DECK_NAME}::Pelajaran {n:02d}"
        d_pel = genanki.Deck(did(pel), pel, description=f"Pelajaran {n:02d} — Kosakata, Grammar, Latihan, Simulasi JLPT.")
        all_decks.append(d_pel)
        deck_objs[pel] = d_pel
        for sub, desc in (("Kosakata", f"Pelajaran {n:02d} — Kosakata & ungkapan & tabel referensi (dua arah, JP↔ID, + English)."),
                          ("Grammar", f"Pelajaran {n:02d} — penjelasan/teori pola tata bahasa (Pola); kartu isian ada di Latihan."),
                          ("Latihan", f"Pelajaran {n:02d} — latihan type-in gabungan: Bunpou + Kotoba (klik untuk campur, atau pilih subdeck Bunpou/Kotoba untuk fokus)."),
                          ("Latihan::Bunpou", f"Pelajaran {n:02d} — latihan type-in grammar: isi bagian rumpang ［ ］; jawaban hiragana/katakana/romaji."),
                          ("Latihan::Kotoba", f"Pelajaran {n:02d} — latihan type-in kosakata: arti → ketik kata Jepang; jawaban hiragana/katakana/romaji."),
                          ("Simulasi JLPT", f"Pelajaran {n:02d} — soal pilihan ganda gaya JLPT N5; opsi A–D bisa diklik (turunan, bukan soal asli).")):
            name = f"{pel}::{sub}"
            deck_objs[name] = genanki.Deck(did(name), name, description=desc)
            all_decks.append(deck_objs[name])

    model_objs = {k: v[0] for k, v in MODELS.items()}
    for nt in notes:
        note = genanki.Note(model=model_objs[nt["model"]], fields=nt["fields"], tags=nt["tags"], guid=nt["guid"])
        deck_objs[nt["deck"]].add_note(note)

    apkg_path = os.path.join(EXPORT, "minna-11-20.apkg")
    pkg = genanki.Package(all_decks)
    pkg.write_to_file(apkg_path)

    # ---------------- manifest + coverage ----------------
    counts = {}
    for nt in notes:
        counts[nt["kind"]] = counts.get(nt["kind"], 0) + 1
    cards_total = sum(nt["cards"] for nt in notes)
    manifest = {
        "root_deck": ROOT_DECK_NAME,
        "notes_total": len(notes),
        "cards_total": cards_total,
        "counts_by_kind": counts,
        "models": {k: {"id": did("model:" + k), "name": v[0].name} for k, v in MODELS.items()},
        "deck_ids": {name: d.deck_id for name, d in deck_objs.items()},
        "apkg": os.path.relpath(apkg_path, ROOT),
        "apkg_sha256": hashlib.sha256(open(apkg_path, "rb").read()).hexdigest(),
        "csv": csv_manifest,
        "lessons": {},
    }
    for n in LESSONS:
        lnotes = [x for x in notes if x["lesson"] == n]
        manifest["lessons"][n] = {
            "vocab": sum(1 for x in lnotes if x["kind"] == "vocab"),
            "vocab_two_way": sum(1 for x in lnotes if x["kind"] == "vocab" and x["cards"] == 2),
            "vocab_one_way": sum(1 for x in lnotes if x["kind"] == "vocab" and x["cards"] == 1),
            "pola": sum(1 for x in lnotes if x["kind"] == "pola"),
            "jlpt": sum(1 for x in lnotes if x["kind"] == "jlpt"),
            "jlpt_bunpou1": sum(1 for x in lnotes if x["kind"] == "jlpt" and x.get("variant") == "Bun no Bunpou 1"),
            "jlpt_yomi": sum(1 for x in lnotes if x["kind"] == "jlpt" and x.get("variant") == "Yomi"),
            "jlpt_hyoki": sum(1 for x in lnotes if x["kind"] == "jlpt" and x.get("variant") == "Hyoki"),
            "jlpt_bunpou2": sum(1 for x in lnotes if x["kind"] == "jlpt" and x.get("variant") == "Bun no Bunpou 2"),
            "latihan_kosakata": sum(1 for x in lnotes if x["kind"] == "latihan_kosakata"),
            "latihan_grammar": sum(1 for x in lnotes if x["kind"] == "latihan_grammar"),
            "cards": sum(x["cards"] for x in lnotes),
            "source_vocab_rows": len(lessons[n]["vocab"]),
            "source_grammar_sections": len(lessons[n]["grammar"]),
        }
    with open(os.path.join(DATA, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(DATA, "coverage.json"), "w", encoding="utf-8") as fh:
        json.dump({"lessons": manifest["lessons"], "totals": {"notes": len(notes), "cards": cards_total, "by_kind": counts}}, fh, ensure_ascii=False, indent=1)

    print("BUILD OK")
    print(" notes:", len(notes), "cards:", cards_total, "by kind:", counts)
    for n in LESSONS:
        L = manifest["lessons"][n]
        print(f" L{n:02d}: vocab {L['vocab']} (2way {L['vocab_two_way']}, 1way {L['vocab_one_way']}), pola {L['pola']}, jlpt {L['jlpt']}, latihanK {L['latihan_kosakata']}, latihanG {L['latihan_grammar']}, cards {L['cards']}")
    print(" apkg:", apkg_path, os.path.getsize(apkg_path), "bytes")


if __name__ == "__main__":
    main()
