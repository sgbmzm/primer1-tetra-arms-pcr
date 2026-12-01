"""בונה את data/chrX_Y_similar.seq.gz: רק האזורים בכרומוזום X שדומים מאוד לכרומוזום Y
(בעיקר האזור שעבר מ-X ל-Y, X-transposed region, בדמיון של כ-99%). משמש לבדיקה המקומית החלקית.
אזורי ה-PAR לא נכללים: הם כבר נמצאים ברצף של Y.

השיטה: כל המילים באורך 32 ברצף Y (בשני הכיוונים) נכנסות לטבלה. כל 8 בסיסים ב-X בודקים
אם המילה שמתחילה שם נמצאת ב-Y. חלון של 10,000 בסיסים שיותר מ-MIN_FRACTION מהמילים שלו נמצאו ב-Y
נחשב דומה. חלונות דומים סמוכים מתאחדים, ומוסיפים שוליים של 2,000 בסיסים.

פורמט הפלט: שורות ">X:<התחלה>-<סוף>" ואחרי כל אחת שורה עם הרצף (מיקומים לפי GRCh38, מ-1).
שימוש: python build_x_homolog.py <chrX.fa> <data dir> <report.md>
"""
import gzip
import os
import sys

K, STEP, BIN, PAD = 32, 8, 10_000, 2_000
MIN_FRACTION = 0.5
PAR1_END, PAR2_START = 2_781_479, 155_701_383      # GRCh38 chrX

x_path, data_dir, report = sys.argv[1:4]
with open(x_path) as f:
    f.readline()
    x = "".join(line.strip() for line in f).upper().encode()
with gzip.open(os.path.join(data_dir, "chrY_GRCh38.seq.gz"), "rb") as f:
    y = f.read().upper()
print("X", len(x), "Y", len(y), flush=True)

comp = bytes.maketrans(b"ACGTN", b"TGCAN")
kmers = set()
for i in range(0, len(y) - K + 1):
    w = y[i:i + K]
    if b"N" not in w:
        kmers.add(w)
print("Y words:", len(kmers), flush=True)

bins = {}
for i in range(PAR1_END, min(len(x), PAR2_START) - K, STEP):
    w = x[i:i + K]
    if b"N" in w:
        continue
    if w in kmers or w.translate(comp)[::-1] in kmers:
        bins[i // BIN] = bins.get(i // BIN, 0) + 1
per_bin = BIN // STEP
similar = sorted(b for b, c in bins.items() if c / per_bin >= MIN_FRACTION)

regions = []
for b in similar:
    s, e = max(PAR1_END + 1, b * BIN + 1 - PAD), min(PAR2_START - 1, (b + 1) * BIN + PAD)
    if regions and s <= regions[-1][1] + 1:
        regions[-1][1] = max(regions[-1][1], e)
    else:
        regions.append([s, e])

total = sum(e - s + 1 for s, e in regions)
with gzip.open(os.path.join(data_dir, "chrX_Y_similar.seq.gz"), "wt", compresslevel=9) as f:
    for s, e in regions:
        f.write(f">X:{s}-{e}\n{x[s - 1:e].decode()}\n")

lines = ["# אזורים בכרומוזום X שדומים ל-Y", "",
         f"- סף: לפחות {MIN_FRACTION:.0%} מהמילים באורך {K} בחלון של {BIN:,} בסיסים נמצאות ב-Y",
         f"- {len(regions)} אזורים, סך הכול {total:,} בסיסים", "",
         "| התחלה | סוף | אורך |", "|---|---|---|"]
lines += [f"| {s:,} | {e:,} | {e - s + 1:,} |" for s, e in regions]
open(report, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("regions:", len(regions), "bases:", total)
