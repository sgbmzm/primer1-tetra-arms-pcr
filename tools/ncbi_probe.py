"""בדיקה (ב-GitHub Actions) של הממשק של BLAST ב-NCBI: שולחים כמה גרסאות (מסד נתונים, EXPECT),
עוקבים אחרי הסטטוס של כל אחת, ומריצים את הניתוח על הראשונה שמסתיימת.
התוצאה: tools/ncbi_probe_result.md, ודוגמה tools/ncbi_probe_sample.json."""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import primer1_plus_ncbi as n  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = {"fo": "TGATCATGCCTAGCCTCATTCCTCTAAA", "ro": "ATGTTAGCCTGGATGGTCACGATCTC",
          "fi": "GAAGGGGAATGATCAGGGTTTGGTTACTT", "ri": "AAAAAAAAAATTGTTTTCAATTTACCCGG"}
VARIANTS = [
    ("GCF_000001405.40_top_level", "1000"),
    ("GCF_000001405.40_top_level", "30"),
    ("genomic/9606/GCF_000001405.40", "1000"),
    ("GPIPE/9606/current/all_top_level", "1000"),
]
log = ["# בדיקת הממשק של NCBI BLAST", ""]


def say(x):
    print(x, flush=True)
    log.append(x)


jobs = []
for db, ev in VARIANTS:
    query = "".join(f">{k}\n{v}\n" for k, v in DESIGN.items())
    try:
        text = n._blast_call({"CMD": "Put", "PROGRAM": "blastn", "DATABASE": db, "QUERY": query,
                              "WORD_SIZE": "7", "EXPECT": ev, "FILTER": "F", "NUCL_REWARD": "1", "NUCL_PENALTY": "-3",
                              "GAPCOSTS": "5 2", "HITLIST_SIZE": "500", "SHORT_QUERY_ADJUST": "true"})
        rid = re.search(r"RID = (\S+)", text)
        rtoe = re.search(r"RTOE = (\d+)", text)
        err = re.findall(r'class="error"[^>]*>(.*?)<', text, re.S)
        say(f"- {db} EXPECT={ev}: RID={rid.group(1) if rid else None} RTOE={rtoe.group(1) if rtoe else None} {err[:2]}")
        if rid:
            jobs.append([db, ev, rid.group(1), time.time(), None])
    except n.NcbiError as e:
        say(f"- {db} EXPECT={ev}: error {e.kind}: {e}")

deadline = time.time() + 22 * 60
done = None
while jobs and time.time() < deadline and any(j[4] is None for j in jobs):
    time.sleep(50)
    for j in jobs:
        if j[4] is not None:
            continue
        text = n._blast_call({"CMD": "Get", "FORMAT_OBJECT": "SearchInfo", "RID": j[2]})
        st = re.search(r"Status=(\w+)", text)
        st = st.group(1) if st else "?"
        print(f"{j[0]} {j[1]} {j[2]} {int(time.time() - j[3])}s {st}", flush=True)
        if st != "WAITING":
            j[4] = (st, int(time.time() - j[3]), "ThereAreHits=yes" in text)
            say(f"- {j[0]} EXPECT={j[1]}: {st} after {j[4][1]} s, hits={j[4][2]}")
            if st == "READY" and done is None:
                done = j
for j in jobs:
    if j[4] is None:
        say(f"- {j[0]} EXPECT={j[1]}: still WAITING after {int(time.time() - j[3])} s (RID {j[2]})")

if done:
    data = n.results(done[2])
    json.dump(data, open(os.path.join(HERE, "ncbi_probe_sample.json"), "w"))
    sites = n.sites_from_json(data, DESIGN)
    say("")
    say(f"## analysis of {done[0]} EXPECT={done[1]}")
    for k, lst in sites.items():
        say(f"- {k}: {len(lst)} places; " + ", ".join(
            f"chr{s['chrom']}:{s['pos3']:,}{'+' if s['strand'] == 1 else '-'} mm{s['mm']}/3'{s['mm3']}{'' if s['exact_ends'] else '~'}"
            for s in lst[:6]))
    say("- products: " + "; ".join(f"{a}+{b} chr{x['chrom']}:{x['pos3']:,} {size}" for a, x, b, y, size in n.products(sites)[:10]))
open(os.path.join(HERE, "ncbi_probe_result.md"), "w", encoding="utf-8").write("\n".join(log) + "\n")
