"""בדיקה חד-פעמית: האם רצפי הייחוס שבתיקייה data זהים לרצפים הרשמיים.
  Y:  data/chrY_GRCh38.seq.gz  מול NCBI NC_000024.10 ומול UCSC hg38 chrY.fa.gz
  MT: data/rCRS_NC_012920.1.fasta  מול NCBI NC_012920.1
שימוש: python verify_reference.py <ncbi_chrY.fa> <ucsc_chrY.fa.gz> <ncbi_rcrs.fa> <out.md>
"""
import gzip
import hashlib
import sys

here = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
data = __import__("os").path.join(here, "..", "data")


def read_fasta(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as f:
        header = f.readline().strip()
        return header, "".join(l.strip() for l in f).upper()


def compare(name, ours, official):
    out = [f"### {name}",
           f"- אורך אצלנו: {len(ours):,} | רשמי: {len(official):,}",
           f"- MD5 אצלנו: `{hashlib.md5(ours.encode()).hexdigest()}` | רשמי: `{hashlib.md5(official.encode()).hexdigest()}`",
           f"- N אצלנו: {ours.count('N'):,} | רשמי: {official.count('N'):,}"]
    if ours == official:
        out.append("- **זהה לגמרי** ✅")
        return out, True
    n = min(len(ours), len(official))
    diffs = [i for i in range(n) if ours[i] != official[i]]
    out.append(f"- **שונה** ❌: {len(diffs):,} מיקומים שונים (בטווח המשותף)")
    for i in diffs[:20]:
        out.append(f"  - מיקום {i + 1:,}: אצלנו {ours[i]}, רשמי {official[i]}")
    return out, False


def main(ncbi_y, ucsc_y, ncbi_mt, out_md):
    with gzip.open(f"{data}/chrY_GRCh38.seq.gz", "rb") as f:
        y = f.read().decode().upper()
    with open(f"{data}/rCRS_NC_012920.1.fasta") as f:
        mt = "".join(l.strip() for l in f if not l.startswith(">")).upper()
    lines = ["# בדיקת רצפי הייחוס מול המקורות הרשמיים", ""]
    ok = True
    for name, ours, path in [("כרומוזום Y מול NCBI (NC_000024.10)", y, ncbi_y),
                             ("כרומוזום Y מול UCSC (hg38 chrY.fa.gz)", y, ucsc_y),
                             ("rCRS מול NCBI (NC_012920.1)", mt, ncbi_mt)]:
        header, seq = read_fasta(path)
        part, same = compare(name, ours, seq)
        lines += part + [f"- כותרת הקובץ הרשמי: `{header[:120]}`", ""]
        ok = ok and same
    if "N" in mt:
        lines.append("הערה: ב-rCRS שלנו מיקום 3107 הוא N, כמו ברשמי (אם הבדיקה למעלה זהה).")
    open(out_md, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines).encode("ascii", "replace").decode())
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(*sys.argv[1:5]) else 1)
