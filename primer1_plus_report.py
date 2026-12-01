"""Primer1 Plus: the texts of the checks (nearby mutations, partial local BLAST), English / Hebrew.
Lines that start with "# " are headings."""

import primer1_plus_check as chk

S = {
    "en": {
        "sev": {"high": "SERIOUS", "medium": "MEDIUM", "info": "info"},
        "near_title": "Nearby mutations - OUTPUT {n}",
        "not_found": "The sequence was not found in chromosome Y (hg38) or in the mitochondria (rCRS), so known mutations cannot be checked. "
                     "(A pasted sequence is found if it is copied from the reference, even with a few changed bases.)",
        "location": "Location: {loc}",
        "branch": "Tested SNP: branch {b}. Tested group: {g} ({n:,} branches in the YFull tree) - the people who are tested, derived or not.",
        "no_branch": "The tested SNP is not in the tree, or it appears in several branches: the tested group is not known, "
                     "so only mutations of large branches are marked.",
        "levels": "Levels: SERIOUS = in the last 5 bases at the 3' end and affects the tested group (or a large part of it); "
                  "MEDIUM = affects the tested group elsewhere in the primer, a sub-branch at the 3' end, "
                  "or a common or often-repeating mutation at the 3' end; info = the rest.",
        "primer_head": "{name} primer: {seq}  (sequence {a}-{b})",
        "none": "No known mutation in this primer.",
        "where": "position {i} in the sequence ({chrom} {g:,})",
        "end3": ", {d} from the 3' end",
        "end3_0": ", the 3' base itself",
        "certain": "the whole tested group has {o}, the sequence has {s} - every tested person differs here",
        "equiv": "an SNP of the tested branch itself ({b}): the derived carriers have {o}, the sequence has {s}",
        "group": "an SNP of the sub-branch {b} ({n:,} branches, {p:.1%} of the group): {s}>{o}",
        "other": "a branch outside the tested group: {b} ({n:,} branches){more}: {s}>{o}",
        "more": " and {k} more branches",
        "names": "  SNP names: {names}",
        "minor": "[info] {k} more places with mutations of small branches outside the tested group (positions in the sequence: {pos}).",
        "summary_title": "Nearby mutations",
        "summary": "Known mutations near the primers:\n{lines}\n\nDetails: enter the OUTPUT number and press \"Nearby mutations\".",
        "sum_line": "OUTPUT {n}: {w}",
        "sum_clean": "OUTPUTs without a serious or medium finding: {nums}",
        "adapted": " {k} bases were changed to what the tested group ({g}) has, instead of the reference.",
        # local BLAST
        "lb_title": "Partial local check (chromosome Y and X) - OUTPUT {n}",
        "lb_scope": "This is a PARTIAL check: all of chromosome Y and {x:,} bases of chromosome X that are very similar to Y "
                    "(mainly the X-transposed region). It is NOT a whole-genome check - for that use Primer-BLAST below.",
        "lb_mt": "The sequence is mitochondrial. This check searches chromosomes Y and X only, so it says little about it: "
                 "use Primer-BLAST (copies of mitochondrial DNA in the nucleus).",
        "lb_ok": "Result: no other product and no other site with 0-1 mismatches.",
        "lb_warn": "Result: attention - see below.",
        "lb_primer": "{name} primer: {seq}",
        "lb_counts": "Other sites: exact {e}, 1 mismatch {m1}, 2 mismatches {m2} (of them without a mismatch in the 3' end: {c})",
        "lb_site": "  {chrom}:{pos:,} {strand}  {mm} mismatches{m3}",
        "lb_site_m3": " ({m3} in the 3' end)",
        "lb_products": "Other possible products (two primers facing each other, up to 3,000 bases):",
        "lb_product": "  {a} at {ca}:{pa:,} + {b} at {cb}:{pb:,} -> {size} bases",
        "lb_no_products": "Other possible products: none found.",
        "lb_expected": "The intended product: {size} bases.",
        "lb_running": "Searching chromosome Y and X...",
















    },
    "he": {
        "sev": {"high": "חמור", "medium": "בינוני", "info": "לידיעה"},
        "near_title": "מוטציות קרובות - פלט {n}",
        "not_found": "הרצף לא נמצא בכרומוזום Y (hg38) או במיטוכונדריה (rCRS), ולכן אי אפשר לבדוק מוטציות ידועות. "
                     "(רצף שהודבק נמצא אם הוא הועתק מהרפרנס, גם אם כמה בסיסים בו שונים.)",
        "location": "מיקום: {loc}",
        "branch": "ה-SNP הנבדק: ענף {b}. הקבוצה הנבדקת: {g} ({n:,} ענפים בעץ של YFull) - האנשים שנבדקים, נגזרים או לא.",
        "no_branch": "ה-SNP הנבדק לא נמצא בעץ, או שהוא מופיע בכמה ענפים: הקבוצה הנבדקת לא ידועה, "
                     "ולכן מסומנות רק מוטציות של ענפים גדולים.",
        "levels": "דרגות: חמור = ב-5 הבסיסים האחרונים בקצה 3' ונוגע לקבוצה הנבדקת (או לחלק גדול ממנה); "
                  "בינוני = נוגע לקבוצה הנבדקת במקום אחר בפריימר, תת-ענף בקצה 3', "
                  "או מוטציה נפוצה או חוזרת בקצה 3'; לידיעה = השאר.",
        "primer_head": "פריימר {name}: {seq}  (ברצף {a}-{b})",
        "none": "אין מוטציה ידועה בפריימר הזה.",
        "where": "מיקום {i} ברצף ({chrom} {g:,})",
        "end3": ", {d} מקצה 3'",
        "end3_0": ", הבסיס האחרון בקצה 3'",
        "certain": "לכל הקבוצה הנבדקת יש {o}, ברצף יש {s} - כל הנבדקים שונים כאן",
        "equiv": "SNP של הענף הנבדק עצמו ({b}): לנגזרים יש {o}, ברצף יש {s}",
        "group": "SNP של תת-הענף {b} ({n:,} ענפים, {p:.1%} מהקבוצה): {s}>{o}",
        "other": "ענף מחוץ לקבוצה הנבדקת: {b} ({n:,} ענפים){more}: {s}>{o}",
        "more": " ועוד {k} ענפים",
        "names": "  שמות ה-SNP: {names}",
        "minor": "[לידיעה] עוד {k} מקומות עם מוטציות של ענפים קטנים מחוץ לקבוצה הנבדקת (מיקומים ברצף: {pos}).",
        "summary_title": "מוטציות קרובות",
        "summary": "מוטציות ידועות קרוב לפריימרים:\n{lines}\n\nלפרטים: מזינים את מספר הפלט ולוחצים \"מוטציות קרובות\".",
        "sum_line": "פלט {n}: {w}",
        "sum_clean": "פלטים בלי ממצא חמור או בינוני: {nums}",
        "adapted": " {k} בסיסים שונו למה שיש לקבוצה הנבדקת ({g}), במקום הרפרנס.",
        "lb_title": "בדיקה מקומית חלקית (כרומוזום Y ו-X) - פלט {n}",
        "lb_scope": "זו בדיקה חלקית: כל כרומוזום Y, ועוד {x:,} בסיסים מכרומוזום X שדומים מאוד ל-Y "
                    "(בעיקר האזור שעבר מ-X ל-Y). זו לא בדיקה בכל הגנום - לשם כך יש את Primer-BLAST למטה.",
        "lb_mt": "הרצף מיטוכונדרי. הבדיקה הזו מחפשת רק בכרומוזומים Y ו-X, ולכן היא לא אומרת עליו הרבה: "
                 "כדאי להשתמש ב-Primer-BLAST (עותקים של DNA מיטוכונדרי בגרעין).",
        "lb_ok": "תוצאה: אין תוצר נוסף, ואין מקום נוסף עם 0-1 אי-התאמות.",
        "lb_warn": "תוצאה: שימו לב - פרטים למטה.",
        "lb_primer": "פריימר {name}: {seq}",
        "lb_counts": "מקומות נוספים: זהה {e}, אי-התאמה אחת {m1}, 2 אי-התאמות {m2} (מתוכם בלי אי-התאמה בקצה 3': {c})",
        "lb_site": "  {chrom}:{pos:,} {strand}  {mm} אי-התאמות{m3}",
        "lb_site_m3": " ({m3} בקצה 3')",
        "lb_products": "תוצרים נוספים אפשריים (שני פריימרים זה מול זה, עד 3,000 בסיסים):",
        "lb_product": "  {a} ב-{ca}:{pa:,} + {b} ב-{cb}:{pb:,} -> {size} בסיסים",
        "lb_no_products": "תוצרים נוספים אפשריים: לא נמצאו.",
        "lb_expected": "התוצר המתוכנן: {size} בסיסים.",
        "lb_running": "מחפש בכרומוזום Y ו-X...",
















    },
}

PRIMER_NAMES = {
    "en": {"fi": "Forward inner", "ri": "Reverse inner", "fo": "Forward outer", "ro": "Reverse outer"},
    "he": {"fi": "פנימי קדמי", "ri": "פנימי אחורי", "fo": "חיצוני קדמי", "ro": "חיצוני אחורי"},
}


def nearby_text(lang, n, design, result, seq_len):
    s, pn = S[lang], PRIMER_NAMES[lang]
    loc, b, g, findings = result
    out = ["# " + s["near_title"].format(n=n)]
    if loc is None:
        return "\n".join(out + [s["not_found"]])
    out.append(s["location"].format(loc=loc.describe()))
    t = chk.tree_of(loc.chrom)
    if b:
        out.append(s["branch"].format(b=b, g=g, n=t.size[t.index[g.upper()]]))
    else:
        out.append(s["no_branch"])
    out.append(s["levels"])
    chrom = "hg38" if loc.chrom == "Y" else "rCRS"
    for key in ("fi", "ri", "fo", "ro"):
        a, z = sorted((design[key + "_p5"], design[key + "_p3"]))
        out.append("# " + s["primer_head"].format(name=pn[key], seq=design[key], a=a, b=z))
        fs = [f for f in findings if f["primer"] == key]
        if not fs:
            out.append(s["none"])
            continue
        minor = [f for f in fs if f["level"] == "other" and f["severity"] == "info"]
        for f in (f for f in fs if f not in minor):
            where = s["where"].format(i=f["index"], chrom=chrom, g=f["genome"])
            if f["dist3"] is not None:
                where += s["end3_0"] if f["dist3"] == 0 else s["end3"].format(d=f["dist3"])
            if f["level"] == "certain":
                what = s["certain"].format(o=f["other_base"], s=f["seq_base"])
            elif f["level"] == "equiv":
                what = s["equiv"].format(b=f["branch"], o=f["other_base"], s=f["seq_base"])
            elif f["level"] == "group":
                gsize = t.size[t.index[g.upper()]] if g else 1
                what = s["group"].format(b=f["branch"], n=f["size"], p=f["size"] / gsize, s=f["seq_base"], o=f["other_base"])
            else:
                more = s["more"].format(k=f["count"] - 1) if f.get("count", 1) > 1 else ""
                what = s["other"].format(b=f["branch"], n=f["size"], more=more, s=f["seq_base"], o=f["other_base"])
            out.append(f"[{s['sev'][f['severity']]}] {where}: {what}")
            if f["names"] and f["severity"] != "info":
                out.append(s["names"].format(names=f["names"][:120]))
        if minor:
            out.append(s["minor"].format(k=len(minor), pos=", ".join(str(f["index"]) for f in minor)))
    return "\n".join(out)


def summary_text(lang, results):
    """results: {n: (loc, b, g, findings)} -> the text of the warning, or None if there is nothing to warn about."""
    s = S[lang]
    worst = {n: chk.worst(r[3]) for n, r in results.items() if r[0] is not None}
    if not any(w in ("high", "medium") for w in worst.values()):
        return None
    lines = [s["sum_line"].format(n=n, w=s["sev"][w]) for n, w in sorted(worst.items()) if w in ("high", "medium")]
    clean = [str(n) for n, w in sorted(worst.items()) if w not in ("high", "medium")]
    if clean:
        lines.append(s["sum_clean"].format(nums=", ".join(clean)))
    return s["summary"].format(lines="\n".join(lines))


def blast_text(lang, n, design, loc, res):
    s, pn = S[lang], PRIMER_NAMES[lang]
    out = ["# " + s["lb_title"].format(n=n), s["lb_scope"].format(x=res["x_bases"])]
    if loc is not None and loc.chrom == "MT":
        out.append(s["lb_mt"])
    expected = res["expected"] or set()
    warn = False
    body = []
    for key in ("fo", "ro", "fi", "ri"):
        sites = [x for x in res["sites"][key] if not (x[0] == "Y" and loc is not None and loc.chrom == "Y" and x[1] in expected)]
        e = sum(1 for x in sites if x[3] == 0)
        m1 = sum(1 for x in sites if x[3] == 1)
        m2 = sum(1 for x in sites if x[3] == 2)
        c = sum(1 for x in sites if x[4] == 0)
        body.append("# " + s["lb_primer"].format(name=pn[key], seq=design[key]))
        body.append(s["lb_counts"].format(e=e, m1=m1, m2=m2, c=c))
        close = [x for x in sites if x[3] <= 1]
        warn = warn or bool(close)
        for x in close[:15]:
            m3 = s["lb_site_m3"].format(m3=x[4]) if x[4] else ""
            body.append(s["lb_site"].format(chrom=x[0], pos=x[1], strand="+" if x[2] == 1 else "-", mm=x[3], m3=m3))
    others = []
    for p in res["products"]:
        intended = (loc is not None and loc.chrom == "Y" and p[1][0] == "Y" and p[1][1] in expected and p[3][1] in expected)
        if intended:
            body.insert(0, s["lb_expected"].format(size=p[4])) if not any(
                l.startswith(s["lb_expected"][:6]) for l in body) else None
        else:
            others.append(p)
    body.append("")
    if others:
        warn = True
        body.append(s["lb_products"])
        for ka, a, kb, b, size in others[:20]:
            body.append(s["lb_product"].format(a=pn[ka], ca=a[0], pa=a[1], b=pn[kb], cb=b[0], pb=b[1], size=size))
    else:
        body.append(s["lb_no_products"])
    out.append(s["lb_warn"] if warn else s["lb_ok"])
    return "\n".join(out + body)

