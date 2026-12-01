"""בדיקה (ב-GitHub Actions): האם הממשק של BLAST ב-NCBI עונה, איזה שם מסד נתונים עובד,
ומה מוציאה הבדיקה המלאה על פריימרים של M269. התוצאה: tools/ncbi_probe_result.md (+ json לדוגמה)."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import primer1_plus_ncbi as n  # noqa: E402

DESIGN = {"fi": "GAAGGGGAATGATCAGGGTTTGGTTACTT", "ri": "AAAAAAAAAATTGTTTTCAATTTACCCGG",
          "fo": "TGATCATGCCTAGCCTCATTCCTCTAAA", "ro": "ATGTTAGCCTGGATGGTCACGATCTC"}
out = ["# בדיקת הממשק של NCBI BLAST", ""]
for db in sys.argv[1:] or [n.DATABASE]:
    t = time.time()
    try:
        n.DATABASE = db
        res = n.check(DESIGN, progress=lambda st, s: print(db, st, s, flush=True) if s % 30 == 0 else None)
        out.append(f"## {db}: עובד ({time.time() - t:.0f} שניות), RID {res['rid']}")
        for k, lst in res["sites"].items():
            out.append(f"- {k}: {len(lst)} מקומות; " + ", ".join(
                f"chr{s['chrom']}:{s['pos3']:,}{'+' if s['strand'] == 1 else '-'} mm{s['mm']}/3'{s['mm3']}{'' if s['exact_ends'] else '~'}"
                for s in lst[:8]))
        out.append("- תוצרים: " + "; ".join(f"{a}+{b} chr{x['chrom']}:{x['pos3']:,} {size}" for a, x, b, y, size in res["products"][:10]))
        data = n.results(res["rid"])
        with open(os.path.join(os.path.dirname(__file__), "ncbi_probe_sample.json"), "w") as f:
            json.dump(data, f)
        break
    except n.NcbiError as e:
        out.append(f"## {db}: נכשל ({e.kind}): {e}")
    out.append("")
open(os.path.join(os.path.dirname(__file__), "ncbi_probe_result.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
