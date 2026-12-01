"""בונה את קובצי הנתונים הקומפקטיים של Primer1 Plus מתוך:
  Msnps_hg38.vcf.gz (שמות SNP בכרומוזום Y, hg38), mtda_mtree.json (עץ המיטוכונדריה, YFull), chrY_GRCh38.txt (רצף Y).
פלט:
  y_snps_hg38.zip   - חלוקה לפי תחילת השם (by_name/XX.tsv: שם\tמיקום) ולפי מיקום (by_pos/NNNN.tsv: מיקום\tref\talt\tשמות), כל חלק קטן
  mt_tree.tsv.gz    - ענף \t ענף-אב \t מוטציות
  chrY_GRCh38.seq.gz - רצף Y כשורה אחת (בלי כותרת ושורות)
שימוש: python build_data.py <תיקיית מקור> <תיקיית יעד>
"""
import collections, gzip, json, os, re, sys, zipfile

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
POS_BUCKET = 100_000

def name_key(name):
    k = re.sub(r"[^A-Z0-9]", "", name.upper())[:3]
    return (k + "__")[:3]

by_name = collections.defaultdict(list)
by_pos = collections.defaultdict(list)
with gzip.open(os.path.join(src, "Msnps_hg38.vcf.gz"), "rt") as f:
    for line in f:
        if line.startswith("#"):
            continue
        c = line.split("\t", 6)
        pos, ids, ref, alt = c[1], c[2], c[3], c[4]
        if len(ref) != 1 or len(alt) != 1:
            continue
        for name in ids.split(";"):
            if name and name != ".":
                by_name[name_key(name)].append(f"{name}\t{pos}")
        by_pos[int(pos) // POS_BUCKET].append(f"{pos}\t{ref}\t{alt}\t{ids}")

with zipfile.ZipFile(os.path.join(dst, "y_snps_hg38.zip"), "w", zipfile.ZIP_LZMA) as z:
    for k, lines in by_name.items():
        z.writestr(f"by_name/{k}.tsv", "\n".join(sorted(lines)) + "\n")
    for k, lines in by_pos.items():
        z.writestr(f"by_pos/{k:04d}.tsv", "\n".join(sorted(lines, key=lambda l: int(l.split("\t")[0]))) + "\n")
print("names:", sum(map(len, by_name.values())), "buckets:", len(by_name), len(by_pos))

tree = json.load(open(os.path.join(src, "mtda_mtree.json"), encoding="utf-8"))
rows = []
def walk(node, parent):
    rows.append(f"{node.get('id','')}\t{parent}\t{node.get('snps','')}")
    for ch in node.get("children", []) or []:
        walk(ch, node.get("id", ""))
walk(tree, "")
with gzip.open(os.path.join(dst, "mt_tree.tsv.gz"), "wt", encoding="utf-8", compresslevel=9) as f:
    f.write("\n".join(rows) + "\n")
print("mt branches:", len(rows))

seq = []
with open(os.path.join(src, "chrY_GRCh38.txt")) as f:
    for line in f:
        if not line.startswith(">"):
            seq.append(line.strip().upper())
seq = "".join(seq)
with gzip.open(os.path.join(dst, "chrY_GRCh38.seq.gz"), "wb", compresslevel=9) as f:
    f.write(seq.encode())
print("chrY length:", len(seq))
