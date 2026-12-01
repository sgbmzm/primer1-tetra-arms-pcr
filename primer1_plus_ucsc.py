"""Primer1 Plus: the outer pair in UCSC In-Silico PCR (https://genome.ucsc.edu/cgi-bin/hgPcr), from the program.

In-Silico PCR searches the whole human genome (hg38) with a pair of primers, using the BLAT index, and answers
in seconds. It finds only products whose primers match almost perfectly: by default the last 15 bases at the
3' end must match exactly. So it is good for the outer pair (another place in the genome that is almost
identical, such as copies in chromosome Y or similar regions in X), but it does not find places with mismatches,
and it is not suitable for the inner primers (they carry a deliberate mismatch near the 3' end).

Connection: the computer's own certificates (truststore, or the Windows store), so a filtering service with
its own certificate (such as NetFree) works when its certificate is installed; or a certificate file next to
the program (EXTRA_CERT_NAMES).
"""
import html
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

HGPCR_URL = "https://genome.ucsc.edu/cgi-bin/hgPcr"
MAX_PRODUCT = 4000
MIN_PERFECT = 15          # the smallest value In-Silico PCR allows
MIN_GOOD = 15
EXTRA_CERT_NAMES = ("netfree-ca.crt", "extra-ca.crt", "extra-ca.pem")


class NetError(Exception):
    """kind: 'connection' (no network / blocked / certificate) or 'server' (an answer that could not be read)."""

    def __init__(self, kind, message):
        super().__init__(message)
        self.kind = kind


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


def fetch(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "primer1-plus (Python urllib)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl_context()) as r:
            return r.read().decode("utf-8", "replace")
    except ssl.SSLError as e:
        raise NetError("connection", f"certificate: {e}")
    except urllib.error.HTTPError as e:
        raise NetError("connection" if e.code in (403, 407, 418, 451) else "server", f"HTTP {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        raise NetError("connection", f"{'certificate: ' if isinstance(e.reason, ssl.SSLError) else ''}{e.reason}")
    except OSError as e:
        raise NetError("connection", str(e))


def query_url(forward, reverse):
    return HGPCR_URL + "?" + urllib.parse.urlencode({
        "org": "Human", "db": "hg38", "wp_target": "genome", "wp_f": forward, "wp_r": reverse,
        "wp_size": MAX_PRODUCT, "wp_perfect": MIN_PERFECT, "wp_good": MIN_GOOD,
        "boolshad.wp_flipReverse": "0", "Submit": "submit"})


_HEAD = re.compile(r">\s*(\S+?):(\d+)([+-])(\d+)\s+(\d+)bp\s+([ACGTNacgtn]+)\s+([ACGTNacgtn]+)")


def parse(page):
    """Products: [dict(chrom, start, end, strand, size, fwd, rev)]."""
    text = html.unescape(re.sub(r"<[^>]+>", "", page))
    out = []
    for m in _HEAD.finditer(text):
        out.append(dict(chrom=m.group(1), start=int(m.group(2)), strand=m.group(3), end=int(m.group(4)),
                        size=int(m.group(5)), fwd=m.group(6).upper(), rev=m.group(7).upper()))
    if not out and "No matches" not in text and "no matches" not in text.lower():
        raise NetError("server", "the answer of UCSC could not be read")
    return out


def check(forward, reverse):
    """Returns dict(products, url) - url is the same search, to open in the browser."""
    url = query_url(forward, reverse)
    return dict(products=parse(fetch(url)), url=url)
