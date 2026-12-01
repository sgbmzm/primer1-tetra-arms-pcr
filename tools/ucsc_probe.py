"""בדיקה (ב-GitHub Actions) של UCSC In-Silico PCR מתוך הקוד: הזוג החיצוני של M269, ושומר דוגמה של הדף."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import primer1_plus_ucsc as u  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__))
out = []
for name, f, r in [("M269 outer", "TGATCATGCCTAGCCTCATTCCTCTAAA", "ATGTTAGCCTGGATGGTCACGATCTC"),
                   ("M269 positive (inner T + outer rev)", "GAAGGGGAATGATCAGGGTTTGGTTACTT", "ATGTTAGCCTGGATGGTCACGATCTC")]:
    t = time.time()
    url = u.query_url(f, r)
    page = u.fetch(url)
    open(os.path.join(HERE, "ucsc_probe_page.html"), "w").write(page) if name == "M269 outer" else None
    try:
        res = u.parse(page)
        out.append(f"- {name}: {len(res)} products in {time.time() - t:.1f} s: " + "; ".join(
            f"{p['chrom']}:{p['start']}{p['strand']}{p['end']} {p['size']}bp" for p in res[:10]))
    except u.NetError as e:
        out.append(f"- {name}: {e}")
    time.sleep(5)
open(os.path.join(HERE, "ucsc_probe_result.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
