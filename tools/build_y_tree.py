"""בונה את data/y_tree.tsv.gz: עץ ה-Y של YFull, עם המיקום (hg38) של כל SNP בעץ.
משמש לבדיקת "מוטציה קרובה" (primer1_plus_check.py).

מקורות:
  current_tree.json   - העץ של YFull (https://github.com/YFullTeam/YTree)
  Msnps_hg38.vcf.gz   - שמות SNP ומיקומים (REF = האלל הקדום, ALT = האלל הנגזר)
  data/chrY_GRCh38.seq.gz - לקביעת המקום של רצף הייחוס בעץ

פורמט הפלט (שורות עם טאב):
  V  <גרסת העץ>
  B  <מספר ענף>  <שם>  <מספר ענף-אב או -1>  <גודל הקבוצה: מספר הענפים מתחתיו כולל הוא עצמו>
  R  <מספר הענף של רצף הייחוס>
  S  <מיקום>  <מספר ענף>  <אלל קדום>  <אלל נגזר>

שימוש: python build_y_tree.py <current_tree.json> <version> <Msnps_hg38.vcf.gz> <data dir>
"""
import gzip
import json
import os
import sys

tree_path, version, msnps_path, data_dir = sys.argv[1:5]
sys.setrecursionlimit(100000)

pos_of = {}
with gzip.open(msnps_path, "rt") as f:
    for line in f:
        if line.startswith("#"):
            continue
        c = line.split("\t", 6)
        if len(c[3]) == 1 and len(c[4]) == 1:
            for name in c[2].split(";"):
                pos_of.setdefault(name, (int(c[1]), c[3], c[4]))

tree = json.load(open(tree_path, encoding="utf-8"))
names, parents, snps = [], [], []


def walk(node, parent):
    idx = len(names)
    names.append(node.get("id") or "ROOT")
    parents.append(parent)
    votes = {}
    for part in (node.get("snps") or "").split(","):
        for nm in part.strip().split("/"):
            nm = nm.strip()
            if nm in pos_of:
                p, a, d = pos_of[nm]
                votes.setdefault(p, []).append((a, d))
    # שמות שונים לאותו SNP מופיעים לפעמים ב-Msnps עם האללים הפוכים: הרוב קובע
    found = {p: max(set(v), key=v.count) for p, v in votes.items()}
    snps.append(found)
    for ch in node.get("children", []):
        walk(ch, idx)


walk(tree, -1)
n = len(names)
size = [1] * n
for i in range(n - 1, 0, -1):          # children always come after their parent
    size[parents[i]] += size[i]
children = [[] for _ in range(n)]
for i in range(1, n):
    children[parents[i]].append(i)

with gzip.open(os.path.join(data_dir, "chrY_GRCh38.seq.gz"), "rb") as f:
    y = f.read()


def derived_fraction(i):
    s = snps[i]
    if not s:
        return None
    return sum(1 for p, (a, d) in s.items() if chr(y[p - 1]) == d) / len(s)


# רצף הייחוס בעץ: מהשורש, כל פעם לענף-הבן שרוב ה-SNP-ים שלו נגזרים ברצף
ref = 0
while True:
    best, best_f = None, 0.5
    for ch in children[ref]:
        fr = derived_fraction(ch)
        if fr is not None and fr > best_f and len(snps[ch]) >= 1:
            best, best_f = ch, fr
    if best is None:
        break
    ref = best
path = []
i = ref
while i >= 0:
    path.append(names[i])
    i = parents[i]
print("reference branch:", names[ref], "| path:", " > ".join(reversed(path[:12])))

out_lines = [f"V\t{version}"]
out_lines += [f"B\t{i}\t{names[i]}\t{parents[i]}\t{size[i]}" for i in range(n)]
out_lines.append(f"R\t{ref}")
rows = sorted((p, i, a, d) for i in range(n) for p, (a, d) in snps[i].items())
out_lines += [f"S\t{p}\t{i}\t{a}\t{d}" for p, i, a, d in rows]
with gzip.open(os.path.join(data_dir, "y_tree.tsv.gz"), "wt", compresslevel=9) as f:
    f.write("\n".join(out_lines) + "\n")
print("branches:", n, "| SNPs with a position:", len(rows))
