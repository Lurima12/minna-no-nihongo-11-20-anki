#!/usr/bin/env python3
"""Parse source/pelajaran-XX.md into structured JSON + furigana helpers.

Outputs data/lessons-XX.json (vocab items, grammar sections) and prints a
coverage summary. Pure stdlib. See DESIGN.md R2-R5, ARCHITECTURE.md pipeline.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "source")
DATA = os.path.join(ROOT, "data")

KANJI = r"\u4e00-\u9fff々〆ヶ"
KANA = r"\u3041-\u309f\u30a0-\u30ff\u30fc"
RE_RUBY = re.compile(rf"([{KANJI}]+)\(([{KANA}]+)\)")
RE_RUBY_DIGIT = re.compile(rf"([0-9０-９])\(([{KANA}]+)\)")
RE_KANJI = re.compile(rf"[{KANJI}]")
RE_SEP = re.compile(r"^\|[\s\-:|]+\|$")
CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔㉕"


def base_reading(s):
    """Plain kana reading from md text with inline furigana like 漢字(かんじ)."""
    s = s.strip()
    s = RE_RUBY.sub(lambda m: m.group(2), s)
    # drop non-furigana parenthetical notes: only remove parens that contain kanji or digits
    return s


def strip_ruby_md(s):
    """Remove furigana parentheses from md text (for plain keys/titles)."""
    return RE_RUBY.sub(lambda m: m.group(1), s).strip()


def to_ruby_html(s):
    """Convert md inline furigana 漢字(かんじ) to <ruby>. Escapes nothing else.
    Digit+counter forms like 4(よっ)つ also become ruby (over the digit)."""
    s = s.strip()
    s = RE_RUBY_DIGIT.sub(lambda m: f"<ruby>{m.group(1)}<rt>{m.group(2)}</rt></ruby>", s)
    return RE_RUBY.sub(lambda m: f"<ruby>{m.group(1)}<rt>{m.group(2)}</rt></ruby>", s)


def _kana_only(t):
    return re.fullmatch(rf"[{KANA}]+", t) is not None


def _align_ruby(K, R):
    """Align a kanji-form string K with its kana reading R and wrap kanji runs in <ruby>.
    Literal (kana/symbol) characters in K are matched against R; kanji runs consume
    the kana up to the next literal anchor. Leftover R is appended (usage bracket)."""
    out = []
    i = j = 0
    n = len(K)
    while i < n:
        if RE_KANJI.match(K[i]):
            k0 = i
            while i < n and RE_KANJI.match(K[i]):
                i += 1
            run = K[k0:i]
            if i == n:
                r_part = R[j:]
                j = len(R)
            else:
                anchor = K[i]
                pos = R.find(anchor, j + 1) if j < len(R) else -1
                if pos >= 0 and _kana_only(R[j:pos].strip() or "あ"):
                    r_part = R[j:pos]
                    j = pos
                else:
                    r_part = ""
            r_part = r_part.strip()
            if r_part and _kana_only(r_part):
                out.append(f"<ruby>{run}<rt>{r_part}</rt></ruby>")
            else:
                out.append(run)
        else:
            ch = K[i]
            if j < len(R) and R[j] == ch:
                out.append(ch)
                j += 1
            elif ch.isdigit():
                out.append(ch)
            else:
                pos = R.find(ch, j)
                if pos >= 0:
                    j = pos + 1
                out.append(ch)
            i += 1
    if j < len(R):
        out.append(R[j:])
    return "".join(out)


def _display_core(kana_col, kanji_col, overrides=None):
    """Core display/reading computation (no verb-group marker handling)."""
    kana_col = (kana_col or "").strip()
    kanji_col = (kanji_col or "").strip()
    reading = base_reading(kana_col.replace("*", "")) if kana_col else base_reading(kanji_col.replace("*", ""))
    # main word kana-only + usage bracket whose kanji form is in the kanji column: います [にほんに～] / [日本に～]
    if kanji_col.startswith("[") and not kana_col.startswith("[") and " [" in kana_col:
        main_kana = kana_col.split(" [")[0].strip()
        br_r = kana_col[kana_col.find("["):]
        aligned = _align_ruby(kanji_col[1:-1], br_r[1:-1])
        return f"{main_kana} [{aligned}]", f"{main_kana} {br_r}"
    if overrides and kanji_col in overrides:
        return overrides[kanji_col][0], overrides[kanji_col][1]
    if not kanji_col or kanji_col == kana_col:
        return to_ruby_html(kanji_col.replace("*", "") or kana_col.replace("*", "")), reading
    has_inline = re.search(rf"[{KANJI}]\([{KANA}]+\)", kanji_col) is not None
    if has_inline:
        return to_ruby_html(kanji_col), base_reading(kanji_col)
    if RE_KANJI.search(kanji_col):
        R = kana_col.replace("*", "")
        R_base = R.split(" (")[0].strip() if " (" in R else R
        if "、" in kanji_col:
            ks = kanji_col.split("、")
            rs = R.split("、")
            if len(rs) == 1:
                rs = [rs[0]] * len(ks)
            if len(rs) == len(ks):
                html = "、".join(_align_ruby(k, r.replace("*", "").strip()) for k, r in zip(ks, rs))
                return html, reading
        html = _align_ruby(kanji_col, R_base)
        if RE_KANJI.search(re.sub(r"<ruby>.*?</ruby>", "", html)):
            html = _align_ruby(kanji_col, R)
        if re.search(rf"<ruby>[^<]+<rt>[^<]*</rt></ruby>", html):
            return html, reading
        if _kana_only(R_base):
            whole = kanji_col.replace("*", "")
            return f"<ruby>{whole}<rt>{R_base}</rt></ruby>", R_base
        return html, reading
    return to_ruby_html(kana_col.replace("*", "")), reading


def display_term(kana_col, kanji_col, overrides=None):
    """Return (display_html, reading). Trailing verb-group marker (Ⅰ/Ⅱ/Ⅲ) is kept on
    the display Term but stripped from the kana Reading."""
    kana_col = (kana_col or "").strip()
    kanji_col = (kanji_col or "").strip()
    marker = ""
    mm = re.search(r"[ⅠⅡⅢ]+$", kanji_col) or re.search(r"[ⅠⅡⅢ]+$", kana_col)
    if mm:
        marker = mm.group(0)
        kanji_col = kanji_col[:len(kanji_col) - len(marker)].strip()
        kana_col = kana_col[:len(kana_col) - len(marker)].strip()
    html, reading = _display_core(kana_col, kanji_col, overrides)
    if marker:
        html = html + marker
    return html, reading


def parse_jp_id(cell):
    """Parse '日本語(にほんご) (bahasa Jepang)' -> ('日本語(にほんご)', 'bahasa Jepang')."""
    cell = cell.strip()
    if " (" in cell and cell.endswith(")"):
        a, b = cell.rsplit(" (", 1)
        return a.strip(), b[:-1].strip()
    return cell, ""


def split_cell(cell):
    """Split '日本語 (arti)' or 'A (x)、B (y)' style cells carefully on top-level. Not used for cells with nested parens."""
    return cell.strip()


def heading_plain(h):
    return strip_ruby_md(h).strip()


def parse_table(lines, i):
    """Parse a markdown table starting at lines[i]; return (header, rows, next_i)."""
    header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
    j = i + 2
    rows = []
    while j < len(lines) and lines[j].startswith("|"):
        cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
        rows.append(cells)
        j += 1
    return header, rows, j


READING_OVERRIDES = {
    # L4 address example rows lack furigana in the md table; readings from the
    # address block right above the table (md lines 168-170, PDF p.31).
    "〒658-0063": ("〒658-0063", "658-0063"),
    "兵庫県": ("<ruby>兵庫県<rt>ひょうごけん</rt></ruby>", "ひょうごけん"),
    "神戸市": ("<ruby>神戸市<rt>こうべし</rt></ruby>", "こうべし"),
    "中央区 三宮": ("<ruby>中央区<rt>ちゅうおうく</rt></ruby> <ruby>三宮<rt>さんのみや</rt></ruby>", "ちゅうおうくさんのみや"),
    "コウベハイツ": ("コウベハイツ", "コウベハイツ"),
    "405号": ("405<ruby>号<rt>ごう</rt></ruby>", "405ごう"),
}


class LessonParser:
    def __init__(self, lesson, lines):
        self.lesson = lesson
        self.lines = lines
        self.vocab = []
        self.grammar = []
        self.notes_text = []      # non-card reference text kept for completeness
        self.seq = 0

    def add_vocab(self, term_display, reading, kanji, meaning_id, section, table, line, hint="", note="", direction="both", derived=False, src_term=""):
        self.seq += 1
        self.vocab.append({
            "id": f"L{self.lesson:02d}-{self.seq:03d}",
            "term": term_display,
            "reading": reading,
            "kanji": kanji,
            "meaning_id": meaning_id,
            "hint": hint,
            "note": note,
            "section": section,
            "table": table,
            "src_line": line,
            "src_term": src_term or strip_ruby_md(kanji or term_display),
            "direction": direction,
            "derived_note": derived,
        })

    # ---------- section I / III tables ----------
    def handle_table_I_III(self, header, rows, start_line, h2, h3, h4):
        h3p = heading_plain(h3)
        h4p = heading_plain(h4)
        section = "kosakata"
        if "練習" in h3p:
            section = "ungkapan"
        elif "会話" in h3p:
            section = "ungkapan" if header and header[0] in ("Ungkapan",) else "kosakata"
        h = header
        if h == ["Hiragana / Katakana", "Kanji", "Arti"]:
            section = "kosakata"
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                kana_c, kanji_c, arti = (r + ["", "", ""])[:3]
                disp, reading = display_term(kana_c, kanji_c)
                note = ""
                # split trailing usage note inside arti? keep whole arti as meaning
                self.add_vocab(disp, reading, strip_ruby_md(kanji_c), arti, section, "I-main", line, note=note)
            return
        if h and h[0] == "Ucapan dalam gambar":
            self.notes_text.append({"type": "skipped_reference", "line": start_line, "h3": h3, "header": h, "rows": len(rows)})
            return
        if h and h[0] == "Nama tempat/perayaan (Jepang)":
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                cell = r[0] if r else ""
                plain = strip_ruby_md(cell)
                if not plain:
                    continue
                self.add_vocab(to_ruby_html(cell), base_reading(cell), plain, "nama tempat/perayaan (Jepang)", "referensi", "tempat-perayaan", line, direction="jp_only", src_term=plain)
            return
        if len(h) == 2 and h2.startswith("III") and "家族" in (h3 + h4):
            hint = ""
            if "わたし" in (h4 + h3):
                hint = "keluarga sendiri"
            elif "田中" in (h4 + h3):
                hint = "keluarga orang lain"
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                term, arti = (r + ["", ""])[:2]
                self.add_vocab(to_ruby_html(term), base_reading(term), strip_ruby_md(term), arti, "referensi", h4p or h3p, line, hint=hint, src_term=strip_ruby_md(term))
            return
        if h == ["Ungkapan", "Arti"] or h == ["Kata", "Arti"] or h == ["Jepang", "Arti"] or h == ["Nama", "Keterangan"]:
            if h2.startswith("III"):
                section = "referensi"
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                term, arti = (r + ["", ""])[:2]
                disp, reading = display_term(term, "")
                self.add_vocab(disp, reading, "", arti, section, h3p or h4p or h2, line, src_term=strip_ruby_md(term))
            return
        if h == ["Jepang", "Arti", "Jepang", "Arti"]:
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                for off in (0, 2):
                    term, arti = r[off], r[off + 1]
                    if not term or not arti or term == "—":
                        continue
                    disp, reading = display_term(term, "")
                    self.add_vocab(disp, reading, "", arti, "referensi", h4p or h3p, line, src_term=strip_ruby_md(term))
            return
        if h and h[0] == "国(くに) Negara":
            seen = set()
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                country_c, person_c, lang_c = (r + ["", "", ""])[:3]
                c_term, c_id = parse_jp_id(country_c)
                disp, reading = display_term(c_term, "")
                if c_term in seen:
                    continue
                seen.add(c_term)
                self.add_vocab(disp, reading, "", c_id, "referensi", "negara", line, src_term=c_term)
                # person
                p_term = RE_RUBY.sub(lambda mm: mm.group(1), person_c)
                p_disp = to_ruby_html(person_c)
                p_read = base_reading(person_c)
                if p_term not in seen:
                    seen.add(p_term)
                    self.add_vocab(p_disp, p_read, p_term, f"orang {c_id}", "referensi", "negara", line, src_term=p_term, derived=True)
                # languages (can be several, separated by 、)
                for part in re.split(r"[、,]", lang_c):
                    part = part.strip()
                    if not part:
                        continue
                    l_term, l_id = parse_jp_id(part)
                    l_plain = strip_ruby_md(l_term)
                    if l_plain in seen or not l_plain:
                        continue
                    seen.add(l_plain)
                    self.add_vocab(to_ruby_html(l_term), base_reading(l_term), l_plain, l_id, "referensi", "negara", line, src_term=l_plain)
            return
        if h and h[0] == "No." and len(h) == 8:
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                for off in (1, 3, 5, 7):
                    if off < len(r) and r[off]:
                        term = r[off]
                        plain = strip_ruby_md(term)
                        self.add_vocab(to_ruby_html(term), base_reading(term), plain, "marga Jepang (nama keluarga)", "referensi", "nama-keluarga", line, direction="jp_only", src_term=plain)
            return
        if h and h[0] == "Lantai":
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                floor, isi, arti = r[0], r[1], r[2]
                self.add_vocab(to_ruby_html(isi), base_reading(isi), strip_ruby_md(isi), arti, "referensi", "toserba", line, note=f"Lantai: {to_ruby_html(floor)}", src_term=strip_ruby_md(isi))
            return
        if h and h[0] == "Nomor":
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                nomor, jp, arti = r[0], r[1], r[2]
                self.add_vocab(to_ruby_html(jp), base_reading(jp), strip_ruby_md(jp), arti, "referensi", "nomor-darurat", line, note=f"Nomor telepon: {nomor}", src_term=strip_ruby_md(jp))
            return
        if h and h[0] == "Bagian":
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                bagian, ket = r[0], r[1]
                disp, reading = display_term("", bagian, READING_OVERRIDES)
                self.add_vocab(disp, reading, strip_ruby_md(bagian), ket, "referensi", "alamat", line, src_term=strip_ruby_md(bagian))
            return
        if h and h[0] == "Tanggal":
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                tgl, nama, arti = r[0], r[1], r[2]
                self.add_vocab(to_ruby_html(nama), base_reading(nama), strip_ruby_md(nama), arti, "referensi", "hari-libur", line, note=f"Tanggal: {to_ruby_html(tgl)}", src_term=strip_ruby_md(nama))
            return
        if h == ["kata benda", "", "kata sifat", "kata benda", "", "kata sifat"]:
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                for base in (0, 3):
                    noun, arti, adj = r[base], r[base + 1], r[base + 2]
                    if noun and noun != "—":
                        disp, reading = display_term("", noun, READING_OVERRIDES)
                        self.add_vocab(disp, reading, noun, arti, "referensi", "warna", line, hint="kata benda", src_term=strip_ruby_md(noun))
                    if adj and adj != "—":
                        self.add_vocab(to_ruby_html(adj), base_reading(adj), strip_ruby_md(adj), arti, "referensi", "warna", line, hint="kata sifat", src_term=strip_ruby_md(adj))
            return
        if h and h[0] == "No." and len(h) == 3:
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                no, jp, arti = r[0], r[1], r[2]
                self.add_vocab(to_ruby_html(jp), base_reading(jp), strip_ruby_md(jp), arti, "referensi", "ruangan", line, src_term=strip_ruby_md(jp))
            return
        # generic 2-col family style tables (no furigana-free header)
        if len(h) == 2 and h2.startswith("III"):
            hint = ""
            if "家族" in h3 or "家族" in h4:
                if "わたし" in h4 or "わたし" in h3:
                    hint = "keluarga sendiri"
                elif "田中" in h4 or "田中" in h3:
                    hint = "keluarga orang lain"
            for k, r in enumerate(rows):
                line = start_line + 2 + k
                term, arti = (r + ["", ""])[:2]
                self.add_vocab(to_ruby_html(term), base_reading(term), strip_ruby_md(term), arti, "referensi", h4p or h3p, line, hint=hint, src_term=strip_ruby_md(term))
            return
        # unknown table in I/III: record for manual review
        self.notes_text.append({"type": "unhandled_table", "line": start_line, "h2": h2, "h3": h3, "h4": h4, "header": h, "rows": rows})

    # ---------- section IV ----------
    def handle_section_IV(self, h2, h3, h4, body_start, body_end, title_override=None):
        # find body lines range
        body = self.lines[body_start:body_end]
        par = re.match(r"^(\d+)\.\s*(.+)$", h3.strip())
        num = int(par.group(1)) if par else 0
        title = par.group(2).strip() if par else h3.strip()
        # The book prefixes continuation headings with '……' (reply marker);
        # inside a pattern title it is just noise, so drop it.
        title = re.sub(r"^[\s\u3000]*……[\s\u3000]*", "", title).strip()
        if num == 0 and self.grammar and title_override is None:
            # continuation sub-heading inside the previous numbered section (e.g. L9 §1)
            prev = self.grammar.pop()
            self.handle_section_IV(h2, f"{prev['num']}. x", h4, body_start, body_end, title_override=(prev["title_md"] + "／" + title))
            return
        if title_override is not None:
            title = title_override
        sec = {"lesson": self.lesson, "num": num, "title_md": title, "title_html": to_ruby_html(title), "title_reading": base_reading(title), "title_plain": strip_ruby_md(title), "src_line": body_start + 1, "body": [], "examples": [], "notes": [], "tables": []}
        cur_ex = None
        i = 0
        while i < len(body):
            L = body[i]
            s = L.strip()
            absolute = body_start + i + 1
            if not s or s == "---":
                i += 1
                continue
            if s.startswith("|") and i + 1 < len(body) and RE_SEP.match(body[i + 1]):
                hdr, rows, nxt = parse_table(body, i)
                sec["tables"].append({"header": hdr, "rows": rows, "line": absolute})
                cur_ex = None
                i = nxt
                continue
            if s and s[0] in CIRCLED:
                no = s[0]
                rest = s[1:].strip()
                cur_ex = {"no": no, "jp_md": rest, "lines": [rest], "line": absolute}
                sec["examples"].append(cur_ex)
                i += 1
                continue
            if s.startswith("[Perhatian") or s.startswith("[Catatan"):
                sec["notes"].append({"text": s, "line": absolute})
                cur_ex = None
                i += 1
                continue
            if cur_ex is not None and (L.startswith("　") or L.startswith("    ") or s.startswith("……")):
                cur_ex["lines"].append(s)
                i += 1
                continue
            # continuation paragraph text
            cur_ex = None
            if sec["body"] and not s.startswith(("1)", "2)", "3)", "4)", "5)")) and body[i - 1].strip() and not body[i - 1].strip().startswith(("|", "①", "②", "③", "④", "⑤", "⑥", "⑦", "⑧", "⑨", "⑩", "⑪", "⑫", "⑬", "⑭", "⑮", "⑯", "⑰", "⑱", "⑲", "⑳")) and not (len(sec["examples"]) and i > 0 and body[i - 1].strip() and body[i - 1].startswith("　")):
                sec["body"][-1]["text"] += " " + s
            else:
                sec["body"].append({"text": s, "line": absolute})
            i += 1
        # post-process examples: separate jp and translations
        for ex in sec["examples"]:
            ls = ex["lines"]
            first = ls[0]
            mnote = re.match(r"^(.*?)\s+(\(frase Kata Benda:.*\))\s*$", first)
            if mnote:
                ex["jp_md"] = mnote.group(1).strip()
                ex["rest"] = [mnote.group(2)] + ls[1:]
            else:
                ex["jp_md"] = first
                ex["rest"] = ls[1:]
        self.grammar.append(sec)

    def parse(self):
        lines = self.lines
        h2 = h3 = h4 = ""
        i = 0
        n = len(lines)
        while i < n:
            L = lines[i]
            if L.startswith("## "):
                h2 = L[3:].strip(); h3 = h4 = ""
                i += 1
                continue
            if L.startswith("### "):
                h3 = L[4:].strip(); h4 = ""
                if h2.startswith("IV."):
                    # find body end: next ### or ##
                    j = i + 1
                    while j < n and not lines[j].startswith(("### ", "## ")):
                        j += 1
                    self.handle_section_IV(h2, h3, h4, i + 1, j)
                    i = j
                    continue
                i += 1
                continue
            if L.startswith("#### "):
                h4 = L[5:].strip()
                i += 1
                continue
            if L.startswith("|") and i + 1 < n and RE_SEP.match(lines[i + 1]):
                header, rows, nxt = parse_table(lines, i)
                if h2.startswith("I.") or h2.startswith("III."):
                    self.handle_table_I_III(header, rows, i + 1, h2, h3, h4)
                i = nxt
                continue
            i += 1
        # dedupe within lesson: identical (display term, meaning, hint) -> drop
        seen = set()
        uniq = []
        for v in self.vocab:
            key = (v["term"], v["meaning_id"], v["hint"])
            if key in seen:
                continue
            seen.add(key)
            uniq.append(v)
        # resolve ID->JP front collisions within lesson
        def front_of(v):
            return (v["meaning_id"] + (f" ({v['hint']})" if v["hint"] else "")).lower()

        groups = {}
        for v in uniq:
            if v["direction"] == "both":
                groups.setdefault(front_of(v), []).append(v)
        for f, vs in groups.items():
            if len(vs) < 2:
                continue
            if f.startswith("marga jepang"):
                for v in vs:
                    v["direction"] = "jp_only"; v["collision_note"] = f"generic clue: {f}"
                continue
            non_ref = [v for v in vs if v["section"] != "referensi"]
            if non_ref:
                keep = non_ref[0]
                for v in vs:
                    if v is not keep:
                        v["direction"] = "jp_only"; v["collision_note"] = f"ID front collides: {f}"
            else:
                for v in vs:
                    v["direction"] = "jp_only"; v["collision_note"] = f"generic reference clue: {f}"
        self.vocab = uniq


def main():
    os.makedirs(DATA, exist_ok=True)
    summary = {}
    for path in sorted(glob.glob(os.path.join(SRC, "pelajaran-*.md"))):
        lesson = int(re.search(r"pelajaran-(\d+)", path).group(1))
        lines = open(path, encoding="utf-8").read().splitlines()
        p = LessonParser(lesson, lines)
        p.parse()
        out = {"lesson": lesson, "header": lines[0] if lines else "", "vocab": p.vocab, "grammar": p.grammar, "unhandled": p.notes_text}
        with open(os.path.join(DATA, f"lessons-{lesson:02d}.json"), "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
        both = sum(1 for v in p.vocab if v["direction"] == "both")
        jp = sum(1 for v in p.vocab if v["direction"] == "jp_only")
        summary[lesson] = {"vocab": len(p.vocab), "both": both, "jp_only": jp, "grammar_sections": len(p.grammar), "examples": sum(len(g["examples"]) for g in p.grammar), "unhandled": len(p.notes_text)}
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    total = {k: sum(v[k] for v in summary.values()) for k in ("vocab", "both", "jp_only", "grammar_sections", "examples", "unhandled")}
    print("TOTAL", total)


if __name__ == "__main__":
    main()
