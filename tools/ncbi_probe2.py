"""בדיקה שנייה: הסטטוס של החיפושים הקודמים, וחיפוש מינימלי (פריימר אחד, הגדרות ברירת מחדל)."""
import os, re, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import primer1_plus_ncbi as n  # noqa: E402

OLD = ["GXF6UVTA014", "GXF746TS014", "GXF7FMK6014", "GXF7SS0E016"]
for rid in OLD:
    t = n._blast_call({"CMD": "Get", "FORMAT_OBJECT": "SearchInfo", "RID": rid})
    print("old", rid, re.findall(r"(Status=\w+|ThereAreHits=\w+)", t), flush=True)
tests = [
    ("minimal-genome", {"PROGRAM": "blastn", "DATABASE": "GCF_000001405.40_top_level", "QUERY": "TGATCATGCCTAGCCTCATTCCTCTAAA"}),
    ("short-genome", {"PROGRAM": "blastn", "DATABASE": "GCF_000001405.40_top_level", "QUERY": "TGATCATGCCTAGCCTCATTCCTCTAAA",
                      "WORD_SIZE": "7", "EXPECT": "1000", "FILTER": "F"}),
    ("minimal-refseq_genomic", {"PROGRAM": "blastn", "DATABASE": "refseq_genomic", "QUERY": "TGATCATGCCTAGCCTCATTCCTCTAAA",
                                "ENTREZ_QUERY": "txid9606[ORGN]"}),
]
jobs = []
for name, p in tests:
    t = n._blast_call(dict(p, CMD="Put"))
    rid = re.search(r"RID = (\S+)", t)
    print("put", name, rid.group(1) if rid else t[:300], flush=True)
    if rid:
        jobs.append([name, rid.group(1), time.time(), None])
end = time.time() + 15 * 60
while time.time() < end and any(j[3] is None for j in jobs):
    time.sleep(45)
    for j in jobs:
        if j[3]:
            continue
        t = n._blast_call({"CMD": "Get", "FORMAT_OBJECT": "SearchInfo", "RID": j[1]})
        st = re.search(r"Status=(\w+)", t)
        st = st.group(1) if st else "?"
        print(j[0], j[1], int(time.time() - j[2]), st, flush=True)
        if st != "WAITING":
            j[3] = st
for rid in OLD:
    t = n._blast_call({"CMD": "Get", "FORMAT_OBJECT": "SearchInfo", "RID": rid})
    print("old-end", rid, re.findall(r"(Status=\w+|ThereAreHits=\w+)", t), flush=True)
