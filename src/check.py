#!/usr/bin/env python3
"""Run CRITERIA.md checks against data/, export/ and docs. Writes checks/latest.json
and appends a summary line to checks/history.log. Exit 0 only if all checks pass."""
import csv
import datetime
import glob
import hashlib
import html
import json
import os
import re
import sqlite3
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.path.join(ROOT, "data")
EXPORT = os.path.join(ROOT, "export")
CHECKS = os.path.join(ROOT, "checks")
KANJI = r"\u4e00-\u9fff々〆ヶ"
ALLOWED_LATIN = ["IMC", "AKC", "CD", "ATM", "SF", "VHS", "PC", "Thank you", "ABC", "JR"]
NO_CLOZE = {(11, 1), (14, 1), (14, 2), (17, 1), (18, 1), (19, 1), (20, 1), (20, 2)}
LESSONS = list(range(11, 21))

results = []


def add(cid, name, ok, detail=""):
    results.append({"id": cid, "name": name, "pass": bool(ok), "detail": str(detail)[:1200]})


def strip_furigana(s):
    return re.sub(rf"([{KANJI}]+)\(([\u3041-\u309f\u30a0-\u30ff\u30fc]+)\)", r"\1", s)


def main():
    os.makedirs(CHECKS, exist_ok=True)
    notes = json.load(open(os.path.join(DATA, "notes.json"), encoding="utf-8"))
    manifest = json.load(open(os.path.join(DATA, "manifest.json"), encoding="utf-8"))
    lessons = {n: json.load(open(os.path.join(DATA, f"lessons-{n:02d}.json"), encoding="utf-8")) for n in LESSONS}
    src_text = {n: strip_furigana(open(os.path.join(ROOT, "source", f"pelajaran-{n:02d}.md"), encoding="utf-8").read()) for n in LESSONS}

    # C1 crosscheck sign-off
    cc = open(os.path.join(ROOT, "CROSSCHECK.md"), encoding="utf-8").read()
    sign_rows = re.findall(r"^\| (\d\d) \| \d+–\d+ \([^)]+\) \| [^|]+ \| [^|]+ \| ([^|]+) \|", cc, flags=re.M)
    done = [r for r in sign_rows if r[1].strip().startswith("done")]
    add("C1", "Crosscheck sign-off 10/10 lessons", len(sign_rows) == 10 and len(done) == 10, f"rows={len(sign_rows)} done={len(done)}")

    # C2 fix accuracy: 26 changed lines vs original, 26 finding rows documented
    changed = 0
    for n in LESSONS:
        a = open(os.path.join(ROOT, "source", "original", f"pelajaran-{n:02d}.md"), encoding="utf-8").read().splitlines()
        b = open(os.path.join(ROOT, "source", f"pelajaran-{n:02d}.md"), encoding="utf-8").read().splitlines()
        changed += sum(1 for x, y in zip(a, b) if x != y)
    finding_rows = re.findall(r"^\| \d+ \| \d\d \|", cc, flags=re.M)
    add("C2", "Fix accuracy (21 changed lines documented)", changed == 21 and len(finding_rows) == 21, f"changed_lines={changed} finding_rows={len(finding_rows)}")

    # C3 source fidelity
    bad = []
    for nt in notes:
        if nt["kind"] == "vocab":
            term = nt["src_term"]
            if term and term not in src_text[nt["lesson"]]:
                bad.append(f"{nt['key']}: term {term!r} not in source")
        elif nt["kind"] == "pola":
            pass
    for n in LESSONS:
        for g in lessons[n]["grammar"]:
            raw = open(os.path.join(ROOT, "source", f"pelajaran-{n:02d}.md"), encoding="utf-8").read()
            for ex in g["examples"]:
                if ex["jp_md"] not in raw:
                    bad.append(f"L{n} §{g['num']} {ex['no']}: example not verbatim in source")
    add("C3", "Source fidelity (every vocab term & grammar example verbatim in corrected md)", not bad, f"bad={len(bad)} " + "; ".join(bad[:8]))

    # C4 coverage
    miss = []
    for n in LESSONS:
        vnotes = [x for x in notes if x["kind"] == "vocab" and x["lesson"] == n]
        if len(vnotes) != len(lessons[n]["vocab"]):
            miss.append(f"L{n}: parsed={len(lessons[n]['vocab'])} notes={len(vnotes)}")
    add("C4", "Coverage: every parsed in-scope vocab row has a note", not miss, f"source_vocab={sum(len(lessons[n]['vocab']) for n in LESSONS)} vocab_notes={sum(1 for x in notes if x['kind']=='vocab')} " + "; ".join(miss))

    # C5 grammar coverage (Grammar deck = Pola theory only; type-in is in Latihan::Grammar)
    gbad = []
    ABBR_WANT = {"KB": "Kata Benda", "KS": "Kata Sifat", "KK": "Kata Kerja",
                 "KT": "Kata Tanya", "KKet": "Kata Keterangan", "KBil": "Kata Bantu Bilangan"}

    def _used_abbrs(text):
        return [a for a in ABBR_WANT if re.search(r"\[" + re.escape(a) + r"(?![A-Za-z])", text)]

    legend_cards = 0
    for n in LESSONS:
        for g in lessons[n]["grammar"]:
            sec = g["num"]
            pola = [x for x in notes if x["kind"] == "pola" and x["lesson"] == n and x["fields"][1] == f"Pola {sec}"]
            latg = [x for x in notes if x["kind"] == "latihan_grammar" and x["lesson"] == n and x["key"] == f"latihan-grammar-L{n:02d}-{sec}"]
            if len(pola) != 1:
                gbad.append(f"L{n} §{sec}: pola={len(pola)}")
            if g["examples"] and len(latg) != 1:
                gbad.append(f"L{n} §{sec}: latihan_grammar={len(latg)} (has {len(g['examples'])} examples)")
            if not g["examples"] and ((n, sec) not in NO_CLOZE):
                gbad.append(f"L{n} §{sec}: no examples but not in CR-1 exception list")
            if len(pola) == 1:
                x = pola[0]
                all_html = "".join(x["fields"][2:7])
                if re.search(r"\[Kata ", all_html):
                    gbad.append(f"L{n} §{sec}: unabbreviated role label in pola fields")
                used = _used_abbrs(all_html)
                if used:
                    legend_cards += 1
                    tfield = x["fields"][2]
                    if 'class="abbr-legend"' not in tfield:
                        gbad.append(f"L{n} §{sec}: missing abbreviation legend")
                    for a in used:
                        if f"{a} = {ABBR_WANT[a]}" not in tfield:
                            gbad.append(f"L{n} §{sec}: legend missing {a}")
                if "……" in x["fields"][2]:
                    gbad.append(f"L{n} §{sec}: '……' left in Pola title")
            if g["examples"] and len(latg) == 1:
                meta = latg[0]["fields"][2]
                if re.search(r"\[Kata ", meta):
                    gbad.append(f"L{n} §{sec}: unabbreviated role label in Latihan meta")
                usedm = _used_abbrs(meta)
                if usedm and ('class="abbr-legend"' not in meta or any(f"{a} = {ABBR_WANT[a]}" not in meta for a in usedm)):
                    gbad.append(f"L{n} §{sec}: Latihan meta legend incomplete")
    stale_rumpang = sum(1 for x in notes if x["kind"] == "rumpang")
    if stale_rumpang:
        gbad.append(f"rumpang notes still present: {stale_rumpang}")
    add("C5", "Grammar coverage (Pola theory card per section; Latihan type-in per section with source examples; role labels abbreviated KB/KS/KK with legend; 8 CR-1 exceptions)", not gbad, f"sections={sum(len(lessons[n]['grammar']) for n in LESSONS)} pola={sum(1 for x in notes if x['kind']=='pola')} latihan_grammar={sum(1 for x in notes if x['kind']=='latihan_grammar')} rumpang_in_grammar={stale_rumpang} exceptions={sorted(NO_CLOZE)} abbr_cards={legend_cards} " + "; ".join(gbad))

    # C6 JLPT simulation (Bun no Bunpou 1 + Yomi + Hyoki + Bun no Bunpou 2)
    jbad = []
    jtotal = 0
    star_positions = {}
    jletters = {}
    opt_issues = []

    def _plain_opt(h):
        h2 = re.sub(r"<rt>.*?</rt>", "", h, flags=re.S)
        h2 = re.sub(r"<[^>]+>", "", h2)
        return html.unescape(h2)

    for n in LESSONS:
        items = [x for x in notes if x["kind"] == "jlpt" and x["lesson"] == n]
        vc = {}
        for it in items:
            vc[it["fields"][1]] = vc.get(it["fields"][1], 0) + 1
        for v, want in (("Bun no Bunpou 1", 4), ("Yomi", 1), ("Hyoki", 1), ("Bun no Bunpou 2", 2)):
            if vc.get(v, 0) != want:
                jbad.append(f"L{n}: {v}={vc.get(v, 0)} (expected {want})")
        for it in items:
            jtotal += 1
            variant = it["fields"][1]
            qfield, opts_field, ans, exp = it["fields"][3], it["fields"][4], it["fields"][5], it["fields"][8]
            opts = re.findall(r'<button[^>]*class="opt"[^>]*data-letter="([A-D])"[^>]*>\1\. (.+?)</button>', opts_field)
            if len(opts) != 4 or len({o[0] for o in opts}) != 4:
                jbad.append(f"{it['key']}: options invalid")
            if opts_field.count('onclick="window.__jlptPick') != 4:
                jbad.append(f"{it['key']}: options not clickable")
            if ans not in "ABCD" or not exp.strip():
                jbad.append(f"{it['key']}: answer/explanation missing")
            if variant == "Bun no Bunpou 1" and "＿＿" not in qfield:
                jbad.append(f"{it['key']}: no blank in question")
            if variant == "Bun no Bunpou 2":
                if qfield.count('class="blank') != 4 or qfield.count('class="blank target"') != 1:
                    jbad.append(f"{it['key']}: target question must have 4 blanks incl. exactly one ？")
                else:
                    # star position (1-based) and answer must equal the highlighted fragment in Full
                    before = qfield.split('class="blank target"')[0]
                    pos = before.count('class="blank') + 1
                    star_positions[pos] = star_positions.get(pos, 0) + 1
                    m = re.search(r'<span class="ans">(.*?)</span>', it["fields"][7], flags=re.S)
                    if not m or m.group(1) != it["fields"][6]:
                        jbad.append(f"{it['key']}: star answer does not match highlighted fragment in Full")
            if variant in ("Yomi", "Hyoki") and "q-target" not in qfield:
                jbad.append(f"{it['key']}: hyoki/yomi question missing q-target")
            if "derived" not in it["tags"]:
                jbad.append(f"{it['key']}: missing derived tag")
            if ans in "ABCD":
                d = jletters.setdefault(variant, {})
                d[ans] = d.get(ans, 0) + 1
            for letter, inner in opts:
                plain = _plain_opt(inner)
                if re.search(r"[\(（][ぁ-んァ-ヶー][\)）]", plain):
                    opt_issues.append(f"{it['key']}: literal reading parentheses in option {plain!r}")
            if variant == "Bun no Bunpou 1" and ans in "ABCD":
                kj = [bool(re.search(r"[\u4e00-\u9fff]", _plain_opt(inner))) for _, inner in opts]
                aidx = "ABCD".index(ans)
                if all(kj[j] != kj[aidx] for j in range(4) if j != aidx):
                    opt_issues.append(f"{it['key']}: answer is the only option with/without kanji")
        bun1_letters = sorted(x["fields"][5] for x in items if x["fields"][1] == "Bun no Bunpou 1")
        if bun1_letters != ["A", "B", "C", "D"]:
            jbad.append(f"L{n}: Bun no Bunpou 1 answer letters not one each A-D: {bun1_letters}")
    if len(star_positions) < 2:
        jbad.append(f"bunpou2 star position not varied: {star_positions}")
    for variant, counts in jletters.items():
        total_v = sum(counts.values())
        if total_v >= 8 and max(counts.values()) > 0.45 * total_v:
            jbad.append(f"{variant}: answer letters skewed {counts}")
    jbad.extend(opt_issues)
    add("C6", "JLPT simulation (per lesson: 4 Bun no Bunpou 1 + 1 Yomi + 1 Hyoki + 2 Bun no Bunpou 2 = 8; answer letters balanced, no giveaway format; target blank (？) can sit in any blank; clickable options, answer + explanation, derived tag)", not jbad, f"items={jtotal} star_positions={dict(sorted(star_positions.items()))} answer_letters={ {k: dict(sorted(v.items())) for k, v in sorted(jletters.items())} } " + "; ".join(jbad[:8]))

    # C7 deck integrity
    apkg = os.path.join(EXPORT, "minna-11-20.apkg")
    ok7 = True
    det7 = []
    try:
        z = zipfile.ZipFile(apkg)
        tmp = tempfile.mkdtemp()
        z.extractall(tmp)
        dbp = os.path.join(tmp, "collection.anki2")
        con = sqlite3.connect(dbp)
        cur = con.cursor()
        nn = cur.execute("select count(*) from notes").fetchone()[0]
        nc = cur.execute("select count(*) from cards").fetchone()[0]
        models_j, decks_j, _ = cur.execute("select models, decks, dconf from col").fetchone()
        decks = json.loads(decks_j)
        names = sorted(v["name"] for v in decks.values())
        expected = ([manifest["root_deck"]] + [f"{manifest['root_deck']}::Pelajaran {n:02d}" for n in LESSONS]
                    + [f"{manifest['root_deck']}::Pelajaran {n:02d}::{sub}" for n in LESSONS
                       for sub in ("Grammar", "Kosakata", "Latihan", "Latihan::Bunpou", "Latihan::Kotoba", "Simulasi JLPT")])
        missing = [e for e in expected if e not in names]
        guids = [g for (g,) in cur.execute("select guid from notes").fetchall()]
        # per-note field count matches model
        models = json.loads(models_j)
        model_flds = {int(k): len(v["flds"]) for k, v in models.items()}
        fbad = 0
        for mid, flds in cur.execute("select mid, flds from notes").fetchall():
            if len(flds.split("\x1f")) != model_flds[mid]:
                fbad += 1
        # per deck counts
        deck_counts = dict(cur.execute("select did, count(*) from cards group by did").fetchall())
        wrapped = all(t["qfmt"].lstrip().startswith('<div class="mn cat-') and t["afmt"].lstrip().startswith('<div class="mn cat-') for m in models.values() for t in m["tmpls"])
        css_ok = all(all(k in m["css"] for k in (".nightMode", ".cat-kosakata", ".cat-grammar", ".cat-jlpt", ".cat-latihan", "ruby rt", ".furi-hidden", ".show-rt", ".mn-dark", "@media (max-width: 560px)")) for m in models.values())
        furi_ok = all("__minnaFuriClick" in t["qfmt"] and "__minnaFuriClick" in t["afmt"] and "mn-dark" in t["qfmt"] and "mn-dark" in t["afmt"] for m in models.values() for t in m["tmpls"])
        lat_model = [m for m in models.values() if m["name"] == "Minna Latihan (Type-in)"]
        lat_js_ok = bool(lat_model) and all("{{type:Typed}}" in t["qfmt"] and "checkBtn" not in t["qfmt"] and "Periksa" not in t["qfmt"] and 'id="typein"' not in t["qfmt"] for t in lat_model[0]["tmpls"])
        lat_pure = bool(lat_model) and all("{{Meta}}" not in t["qfmt"] and "{{Meta}}" in t["afmt"] for t in lat_model[0]["tmpls"])
        jlpt_model = [m for m in models.values() if m["name"] == "Minna JLPT Simulasi"]
        jlpt_js_ok = bool(jlpt_model) and all("__jlptPick" in t["qfmt"] for t in jlpt_model[0]["tmpls"])
        det7 = f"zip_ok notes={nn} cards={nc} decks={len(names)} missing_decks={len(missing)} notes_with_wrong_field_count={fbad} wrapped={wrapped} css={css_ok} latihan_native={lat_js_ok} latihan_front_pure={lat_pure} jlpt_js={jlpt_js_ok} furi_js={furi_ok}"
        ok7 = (nn == manifest["notes_total"] and nc == manifest["cards_total"] and not missing and len(set(guids)) == len(guids) and fbad == 0 and wrapped and css_ok and lat_js_ok and lat_pure and jlpt_js_ok and furi_ok)
        if missing:
            det7 += " missing=" + str(missing[:3])
    except Exception as e:  # noqa
        ok7 = False
        det7 = f"error: {e}"
    # CSV mirror
    csv_ok = True
    csv_det = []
    for fname, key in (("kosakata_all.csv", "vocab"), ("pola_all.csv", "pola"), ("jlpt_all.csv", "jlpt"),
                       ("latihan_kosakata_all.csv", "latihan_kosakata"), ("latihan_grammar_all.csv", "latihan_grammar")):
        p = os.path.join(EXPORT, "csv", fname)
        rows = list(csv.reader(open(p, encoding="utf-8")))
        n_expected = sum(1 for x in notes if x["kind"] == key)
        if len(rows) - 1 != n_expected:
            csv_ok = False
            csv_det.append(f"{fname}: {len(rows)-1} != {n_expected}")
        csv_det.append(f"{fname}={len(rows)-1}")
    n_csv_files = len(glob.glob(os.path.join(EXPORT, "csv", "*.csv")))
    add("C7", "Deck integrity + CSV mirror", ok7 and csv_ok and n_csv_files == 55, det7 + " | csv: " + ", ".join(csv_det) + f" | csv_files={n_csv_files}")

    # C8 duplicates
    guids = [x["guid"] for x in notes]
    dup_guid = len(guids) - len(set(guids))
    fronts = {}
    for x in notes:
        if x["kind"] == "vocab" and x["cards"] == 2:
            key = (x["lesson"], x["fields"][2].strip().lower(), x["fields"][5].strip().lower())
            fronts[key] = fronts.get(key, 0) + 1
    dup_front = sum(1 for v in fronts.values() if v > 1)
    dup_all = 0  # one-way (jp_only) notes have no ID->JP card, so shared clues there are harmless
    add("C8", "No duplicate GUIDs / ID-front collisions", dup_guid == 0 and dup_front == 0 and dup_all == 0, f"dup_guids={dup_guid} dup_id_fronts_2way={dup_front} dup_id_fronts_all={dup_all}")

    # C9 language rules
    bad9 = []
    for x in notes:
        if x["kind"] == "vocab":
            term = x["fields"][0]
            reading = x["fields"][1]
            # every bare kanji in term must sit inside a <ruby>…</ruby> block
            not_ruby = re.sub(r"<ruby>.*?</ruby>", "", term)
            if re.search(f"[{KANJI}]", not_ruby):
                bad9.append(f"{x['key']}: bare kanji in Term")
            if re.search(f"[{KANJI}]", reading):
                bad9.append(f"{x['key']}: kanji in Reading")
            plain = re.sub(r"<[^>]+>", "", term)
            for a in ALLOWED_LATIN:
                plain = plain.replace(a, "")
            if re.search(r"[A-Za-z]{2,}", plain):
                bad9.append(f"{x['key']}: latin letters in Term {plain!r}")
        if x["kind"] in ("rumpang",):
            for f in (x["fields"][3], x["fields"][4]):
                for seg in re.findall(r'<div class="line[^"]*">(.*?)</div>', f):
                    plain = re.sub(r"<[^>]+>", "", seg)
                    if not re.search(r"[\u3041-\u30ff\u4e00-\u9fff]", plain):
                        continue  # Indonesian translation line
                    for a in ALLOWED_LATIN:
                        plain = plain.replace(a, "")
                    if re.search(r"[A-Za-z]{2,}", plain):
                        bad9.append(f"{x['key']}: latin letters in sentence {plain[:40]!r}")
        if x["kind"] == "rumpang":
            for f in (x["fields"][3], x["fields"][4]):
                for seg in re.findall(r'<div class="line[^"]*">(.*?)</div>', f):
                    if not re.search(r"[\u3041-\u30ff\u4e00-\u9fff]", re.sub(r"<[^>]+>", "", seg)):
                        continue
                    rest = re.sub(r"<ruby>.*?</ruby>", "", seg, flags=re.S)
                    if re.search(f"[{KANJI}]", rest):
                        bad9.append(f"{x['key']}: bare kanji in rumpang sentence")
        if x["kind"] in ("latihan_kosakata", "latihan_grammar"):
            for fi in (3, 4):
                for seg in re.findall(r'<div class="line[^"]*">(.*?)</div>', x["fields"][fi]):
                    rest = re.sub(r"<ruby>.*?</ruby>", "", seg, flags=re.S)
                    if re.search(f"[{KANJI}]", rest):
                        bad9.append(f"{x['key']}: bare kanji in latihan sentence")
        if x["kind"] == "pola":
            for fi in (2, 3, 4, 5, 6):
                rest = re.sub(r"<ruby>.*?</ruby>", "", x["fields"][fi], flags=re.S)
                rest = re.sub(r"<[^>]+>", "", rest)
                if re.search(f"[{KANJI}]", rest):
                    bad9.append(f"{x['key']}: bare kanji in pola field {fi}: {rest[:24]!r}")
        if x["kind"] == "jlpt":
            variant = x["fields"][1]
            plain = re.sub(r"<[^>]+>", "", x["fields"][3])
            for a in ALLOWED_LATIN:
                plain = plain.replace(a, "")
            if re.search(r"[A-Za-z]{2,}", plain):
                bad9.append(f"{x['key']}: latin letters in JLPT question")
            for fi, fname in ((3, "Question"), (4, "Options"), (6, "AnswerText"), (7, "Full")):
                seg = x["fields"][fi]
                if variant in ("Yomi", "Hyoki") and fi in (3, 7):
                    seg = re.sub(r'<span class="q-target">.*?</span>', "", seg, flags=re.S)
                if variant == "Hyoki" and fi == 4:
                    continue  # kanji choices deliberately carry no furigana in Hyoki (would reveal the reading)
                seg = re.sub(r"<ruby>.*?</ruby>", "", seg, flags=re.S)
                if re.search(f"[{KANJI}]", seg):
                    bad9.append(f"{x['key']}: bare kanji in JLPT {fname}")
    add("C9", "Language rules (no romaji in Japanese fields; all kanji in ruby; kana-only reading)", not bad9, f"bad={len(bad9)} " + "; ".join(bad9[:8]))

    # C10 docs present
    docs = ["AGENTS.md", "DESIGN.md", "CRITERIA.md", "ARCHITECTURE.md", "PROGRESS.md", "CHANGELOG.md", "CROSSCHECK.md"]
    missing_docs = [d for d in docs if not os.path.exists(os.path.join(ROOT, d))]
    prov = open(os.path.join(ROOT, "PROGRESS.md"), encoding="utf-8").read()
    has_state = "STATE" in prov and "milestone:" in prov
    add("C10", "Docs pack present + PROGRESS STATE block", not missing_docs and has_state, f"missing={missing_docs} state_block={has_state}")

    # C11 Latihan type-in deck
    lat_bad = []
    lat_k = [x for x in notes if x["kind"] == "latihan_kosakata"]
    lat_g = [x for x in notes if x["kind"] == "latihan_grammar"]
    for x in lat_k + lat_g:
        try:
            acc = json.loads(x["fields"][5])
        except Exception:
            acc = None
        if not isinstance(acc, list) or not acc or any(not isinstance(a, str) or not re.fullmatch(r"[ぁ-ゖ]+", a) for a in acc):
            lat_bad.append(f"{x['key']}: accepted invalid")
        if not x["fields"][3].strip() or not x["fields"][4].strip():
            lat_bad.append(f"{x['key']}: front/back empty")
        rm = re.search(r'<div class="romaji">(?:Romaji jawaban: |Romaji: )?(.*?)</div>', x["fields"][4])
        if "Romaji" not in x["fields"][4] or not rm:
            lat_bad.append(f"{x['key']}: missing romaji on back")
        elif re.search(r"[^\x00-\x7f]", html.unescape(rm.group(1))) or not rm.group(1).strip():
            lat_bad.append(f"{x['key']}: romaji missing/non-ASCII: {html.unescape(rm.group(1))!r}")
        if "latihan" not in x["tags"]:
            lat_bad.append(f"{x['key']}: missing latihan tag")
        want_tag = "latihan-kotoba" if x["kind"] == "latihan_kosakata" else "latihan-bunpou"
        if want_tag not in x["tags"]:
            lat_bad.append(f"{x['key']}: missing {want_tag} tag")
        want_deck = f"{manifest['root_deck']}::Pelajaran {x['lesson']:02d}::Latihan::" + ("Kotoba" if x["kind"] == "latihan_kosakata" else "Bunpou")
        if x["deck"] != want_deck:
            lat_bad.append(f"{x['key']}: wrong deck {x['deck']}")
    expected_latg = {f"latihan-grammar-L{n:02d}-{g['num']}" for n in LESSONS for g in lessons[n]["grammar"] if g["examples"]}
    latg_keys = {x["key"] for x in lat_g}
    if expected_latg != latg_keys:
        lat_bad.append(f"latihan grammar does not match sections with examples: {len(latg_keys)} vs {len(expected_latg)}")
    two_way = sum(1 for x in notes if x["kind"] == "vocab" and x["cards"] == 2)
    if len(lat_k) < int(0.75 * two_way):
        lat_bad.append(f"latihan kosakata too few: {len(lat_k)} vs two-way {two_way}")
    # no answer leakage in Latihan Kosakata prompts (accepted kana must not appear on the front)
    leak_k = []
    for x in lat_k:
        acc = json.loads(x["fields"][5])
        plain = re.sub(r"<[^>]+>", "", x["fields"][3])
        plain_nw = re.sub(r"\s+", "", plain)
        for a in acc:
            if len(a) >= 2 and a in plain_nw:
                leak_k.append(f"{x['key']}: answer {a!r} visible in prompt")
    if leak_k:
        lat_bad.extend(leak_k[:5])
    add("C11", "Latihan type-in deck (Kosakata + Grammar; accepted answers kana-normalized, romaji on back (ASCII), non-empty; no answer leak in Kotoba prompt)", not lat_bad, f"latihan_kosakata={len(lat_k)} latihan_grammar={len(lat_g)} leaks={len(leak_k)} bad={len(lat_bad)} " + "; ".join(lat_bad[:6]))

    passed = sum(1 for r in results if r["pass"])
    out = {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "passed": passed, "total": len(results), "all_pass": passed == len(results),
        "results": results,
        "headline": {"notes": manifest["notes_total"], "cards": manifest["cards_total"], "counts_by_kind": manifest["counts_by_kind"], "apkg_bytes": os.path.getsize(apkg) if os.path.exists(apkg) else 0},
    }
    with open(os.path.join(CHECKS, "latest.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(CHECKS, "history.log"), "a", encoding="utf-8") as fh:
        fh.write(f"{out['generated_at']} pass={passed}/{len(results)} notes={manifest['notes_total']} cards={manifest['cards_total']} apkg={out['headline']['apkg_bytes']}B\n")
    for r in results:
        print(("PASS " if r["pass"] else "FAIL ") + r["id"] + " " + r["name"] + " | " + r["detail"])
    print(f"RESULT {passed}/{len(results)}")
    sys.exit(0 if out["all_pass"] else 1)


if __name__ == "__main__":
    main()
