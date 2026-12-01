"""Primer1 Plus: whole-genome check from inside the program, with the official NCBI BLAST URL API.
https://blast.ncbi.nlm.nih.gov/doc/blast-help/urlapi.html

The 4 primers are sent together (one search) to blastn with settings for short sequences, against the
human genome (GRCh38). The results come back as JSON and are analysed here like the local check:
where each primer binds, how many mismatches (and how many in the 3' end), and which two primers can
make a product. Primer bases that BLAST did not align (at the ends) are checked by fetching that piece
of the genome from NCBI (E-utilities), so the 3' end is counted correctly.

NCBI usage rules that are kept here: at most one request every 10 seconds to BLAST, the status of a
search is asked at most once a minute (after a first wait), "tool" and "email" are sent.

Connection: the computer's own certificates are used (truststore, or the Windows store), so a filtering
service with its own certificate (such as NetFree) works when its certificate is installed in the
system. A certificate file can also be put next to the program (see EXTRA_CERT_NAMES).
"""
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BLAST_URL = "https://blast.ncbi.nlm.nih.gov/Blast.cgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
TOOL = "primer1-plus"
EMAIL = "primer1plus@users.noreply.github.com"
DATABASE = "GCF_000001405.40_top_level"         # GRCh38.p14, all chromosomes (checked by tools/ncbi_probe)
MAX_MISMATCH = 3          # sites with more mismatches are not listed
MAX_PRODUCT = 3000
END3 = 5
EXTRA_CERT_NAMES = ("netfree-ca.crt", "extra-ca.crt", "extra-ca.pem")

CHROM = {f"NC_{n:06d}": str(n) for n in range(1, 23)}
CHROM.update({"NC_000023": "X", "NC_000024": "Y", "NC_012920": "MT"})


class NcbiError(Exception):
    """kind: 'connection' (no network / blocked / certificate), 'ncbi' (NCBI refused or failed), 'cancel'."""

    def __init__(self, kind, message):
        super().__init__(message)
        self.kind = kind


# ======================= connection =======================
def _program_dir():
    return os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))


def ssl_context():
    try:
        import truststore                       # the operating system's certificates (all systems)
        ctx = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    except Exception:
        ctx = ssl.create_default_context()      # on Windows this also reads the Windows store
    for folder in (_program_dir(), os.path.expanduser("~")):
        for name in EXTRA_CERT_NAMES:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                try:
                    ctx.load_verify_locations(path)
                except Exception:
                    pass
    return ctx


_ctx = None
_last_blast_call = 0.0


def _request(url, data=None, timeout=60):
    global _ctx
    if _ctx is None:
        _ctx = ssl_context()
    body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers={"User-Agent": f"{TOOL} (Python urllib)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=_ctx) as r:
            return r.read().decode("utf-8", "replace")
    except ssl.SSLError as e:
        raise NcbiError("connection", f"certificate: {e}")
    except urllib.error.HTTPError as e:
        raise NcbiError("connection" if e.code in (403, 407, 418, 451) else "ncbi", f"HTTP {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        reason = e.reason
        kind = "connection"
        raise NcbiError(kind, f"{'certificate: ' if isinstance(reason, ssl.SSLError) else ''}{reason}")
    except OSError as e:
        raise NcbiError("connection", str(e))


def _blast_call(params, cancel=None):
    """A call to BLAST, at least 10 seconds after the previous one."""
    global _last_blast_call
    _sleep(max(0.0, _last_blast_call + 10 - time.time()), cancel)
    _last_blast_call = time.time()
    params = dict(params, tool=TOOL, email=EMAIL)
    if params.get("CMD") == "Put":
        return _request(BLAST_URL, params)
    return _request(BLAST_URL + "?" + urllib.parse.urlencode(params))


def _sleep(seconds, cancel):
    end = time.time() + seconds
    while time.time() < end:
        if cancel and cancel():
            raise NcbiError("cancel", "cancelled")
        time.sleep(min(0.5, end - time.time()) if end > time.time() else 0)


# ======================= search =======================
def submit(primers, database=DATABASE, cancel=None):
    """primers: {name: sequence}. Returns (RID, estimated seconds)."""
    query = "".join(f">{k}\n{v}\n" for k, v in primers.items())
    text = _blast_call({
        "CMD": "Put", "PROGRAM": "blastn", "DATABASE": database, "QUERY": query,
        # lighter than before (that searched over 25 minutes): repeats (such as AAAAAAAAAA) are masked only
        # for finding the start of a match ("m L"), so a primer with a repeat does not make millions of seeds
        "WORD_SIZE": "7", "EXPECT": "100", "FILTER": "m L", "NUCL_REWARD": "1", "NUCL_PENALTY": "-3",
        "GAPCOSTS": "5 2", "HITLIST_SIZE": "100",
    }, cancel)
    m = re.search(r"RID = (\S+)", text)
    if not m:
        msg = re.search(r'<p class="error">(.*?)</p>', text, re.S)
        raise NcbiError("ncbi", msg.group(1).strip() if msg else "no RID in the answer of NCBI")
    rtoe = re.search(r"RTOE = (\d+)", text)
    return m.group(1), int(rtoe.group(1)) if rtoe else 30


def wait(rid, first_wait, cancel=None, progress=None, max_minutes=40):
    """Wait until the search is ready (status asked at most once a minute)."""
    start = time.time()
    delay = max(15, min(first_wait, 60))
    while True:
        if progress:
            progress(int(time.time() - start))
        step_end = time.time() + delay
        while time.time() < step_end:
            if progress:
                progress(int(time.time() - start))
            _sleep(min(1, step_end - time.time()), cancel)
        text = _blast_call({"CMD": "Get", "FORMAT_OBJECT": "SearchInfo", "RID": rid}, cancel)
        status = re.search(r"Status=(\w+)", text)
        status = status.group(1) if status else "UNKNOWN"
        if status == "READY":
            return "ThereAreHits=yes" in text
        if status in ("FAILED", "UNKNOWN"):
            raise NcbiError("ncbi", f"the search {rid} ended with status {status}")
        if time.time() - start > max_minutes * 60:
            raise NcbiError("ncbi", "NCBI did not finish in time")
        delay = 60


def results(rid, cancel=None):
    text = _blast_call({"CMD": "Get", "FORMAT_TYPE": "JSON2_S", "RID": rid}, cancel)
    try:
        return json.loads(text)
    except ValueError:
        raise NcbiError("ncbi", "the results are not JSON: " + text[:200])


# ======================= analysis =======================
def _comp(s):
    return s.upper().translate(str.maketrans("ACGTN", "TGCAN"))[::-1]


def fetch_piece(accession, start, stop, cancel=None):
    """A piece of a chromosome (1-based, inclusive), + strand."""
    _sleep(0.4, cancel)                           # E-utilities: at most 3 requests a second
    text = _request(EFETCH_URL + "?" + urllib.parse.urlencode({
        "db": "nuccore", "id": accession, "rettype": "fasta", "retmode": "text",
        "seq_start": start, "seq_stop": stop, "tool": TOOL, "email": EMAIL}))
    return "".join(l.strip() for l in text.splitlines() if not l.startswith(">")).upper()


def sites_from_json(data, primers, cancel=None, max_fetch=60):
    """{primer: [site]} with site = dict(acc, chrom, pos3, strand (+1: extends to higher positions), mm, mm3, exact_ends)."""
    out = {k: [] for k in primers}
    fetches = 0
    reports = data.get("BlastOutput2", [])
    for rep in reports:
        search = rep.get("report", {}).get("results", {}).get("search", {})
        name = search.get("query_title", "").split()[0] if search.get("query_title") else None
        if name not in primers:
            continue
        primer = primers[name].upper()
        L = len(primer)
        for hit in search.get("hits", []):
            desc = hit.get("description", [{}])[0]
            acc = desc.get("accession", "")
            chrom = CHROM.get(acc.split(".")[0])
            if chrom is None:
                continue                                    # alternative loci, patches: the main chromosomes only
            for h in hit.get("hsps", []):
                qf, qt = h["query_from"], h["query_to"]
                plus = h.get("hit_strand", "Plus") == "Plus"
                hf, ht = h["hit_from"], h["hit_to"]
                # the genome place of the whole primer (extend the unaligned ends)
                if plus:
                    g_start = hf - (qf - 1)
                else:
                    g_start = min(hf, ht) - (L - qt)     # minus strand: query base L is at the lowest position
                g_end = g_start + L - 1
                aligned_mm = sum(1 for a, b in zip(h.get("qseq", ""), h.get("hseq", "")) if a != b)
                unaligned = (qf - 1) + (L - qt)
                if aligned_mm > MAX_MISMATCH:
                    continue
                genome = None
                if unaligned and aligned_mm + unaligned > 0 and fetches < max_fetch:
                    try:
                        piece = fetch_piece(acc, g_start, g_end, cancel)
                        fetches += 1
                        genome = piece if plus else _comp(piece)
                    except NcbiError as e:
                        if e.kind == "cancel":
                            raise
                if genome is None and not unaligned:
                    genome = primer if not aligned_mm else None
                if genome is not None and len(genome) == L:
                    mm = [j for j in range(L) if genome[j] != primer[j]]
                    exact = True
                else:
                    # count the aligned mismatches + every unaligned base as a mismatch (careful side)
                    mm = [j for j, (a, b) in enumerate(zip(h.get("qseq", ""), h.get("hseq", ""))) if a != b]
                    mm = [qf - 1 + j for j in mm] + list(range(qf - 1)) + list(range(qt, L))
                    exact = False
                if len(mm) > MAX_MISMATCH:
                    continue
                mm3 = sum(1 for j in mm if j >= L - END3)
                pos3 = g_end if plus else g_start
                out[name].append(dict(acc=acc, chrom=chrom, pos3=pos3, strand=1 if plus else -1,
                                      mm=len(mm), mm3=mm3, exact_ends=exact))
    for k in out:                                           # one line per place
        seen, uniq = set(), []
        for s in sorted(out[k], key=lambda s: (s["mm"], s["chrom"], s["pos3"])):
            key = (s["acc"], s["pos3"], s["strand"])
            if key not in seen:
                seen.add(key)
                uniq.append(s)
        out[k] = uniq
    return out


def products(sites):
    """Pairs of binding sites (no mismatch in the 3' end, at most 2 mismatches) facing each other."""
    bind = [(k, s) for k, lst in sites.items() for s in lst if s["mm3"] == 0 and s["mm"] <= 2]
    out = []
    for ka, a in bind:
        if a["strand"] != 1:
            continue
        for kb, b in bind:
            if b["strand"] != -1 or b["acc"] != a["acc"]:
                continue
            size = b["pos3"] - a["pos3"] + 1
            if 0 < size <= MAX_PRODUCT:
                out.append((ka, a, kb, b, size))
    return sorted(out, key=lambda p: (p[4], p[0]))


def check(design, cancel=None, progress=None):
    """The whole check for one Primer1 design. progress(stage, seconds) - stage: submit/wait/fetch.
    Returns dict(rid, sites, products, database)."""
    primers = {k: design[k] for k in ("fo", "ro", "fi", "ri")}
    if progress:
        progress("submit", 0)
    rid, rtoe = submit(primers, cancel=cancel)
    if progress:
        progress("rid", rid)
    wait(rid, rtoe, cancel, (lambda s: progress("wait", s)) if progress else None)
    if progress:
        progress("fetch", 0)
    data = results(rid, cancel)
    sites = sites_from_json(data, primers, cancel)
    return dict(rid=rid, sites=sites, products=products(sites), database=DATABASE)
