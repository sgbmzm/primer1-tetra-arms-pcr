"""
primer_blast_link.py

Helpers for checking Primer1 results against the whole genome with
NCBI Primer-BLAST (https://www.ncbi.nlm.nih.gov/tools/primer-blast/).

  parse_outputs(text)            -> list of designs read from the Primer1 output text
  primer_pairs(design, derived)  -> the two pairs to check: outer pair and positive pair
  primer_blast_url(left, right, ...) -> a Primer-BLAST address with every field filled in

The address only fills in the form. Primer-BLAST itself runs on the NCBI server
after the user presses "Get Primers" in the browser.
"""

import re
from urllib.parse import urlencode

PRIMER_BLAST_URL = "https://www.ncbi.nlm.nih.gov/tools/primer-blast/index.cgi"

# Default specificity settings for the whole-genome check
DEFAULT_SETTINGS = dict(
    database="refseq_representative_genomes",   # "Refseq representative genomes"
    organism="Homo sapiens",
    total_mismatch=2,          # at least 2 total mismatches to unintended targets
    end3_mismatch=2,           # ... including at least 2 mismatches
    max_target_size=2000,      # max size of an unintended product
    ignore_mismatch=6,         # ignore targets with 6 or more mismatches
)

# "within the last N bps at the 3' end":
# outer pair 5 (the Primer-BLAST default). The inner (allele-specific) primer
# carries a deliberate mismatch near its 3' end, so the positive pair is
# checked with 2.
OUTER_REGION_LENGTH = 5
POSITIVE_REGION_LENGTH = 2


_OUT_SPLIT = re.compile(r"\*+OUTPUT (\d+)\*+")
_PRIMER_LINE = re.compile(r"^\s*(\d+)\s+([ACGTN]+)\s+(\d+)\s+(-?\d+)\s*(?:\|.*)?$", re.M)   # "| real ~.." may follow


def parse_outputs(text):
    """Read every OUTPUT block of the Primer1 text into a dictionary."""
    designs = []
    parts = _OUT_SPLIT.split(text)
    # parts = [before, num1, block1, num2, block2, ...]
    for i in range(1, len(parts) - 1, 2):
        num = int(parts[i])
        block = parts[i + 1]
        m_fi = re.search(r"Forward inner primer \((\w+) allele\)", block)
        m_ri = re.search(r"Reverse inner primer \((\w+) allele\)", block)
        lines = _PRIMER_LINE.findall(block)
        if not (m_fi and m_ri and len(lines) >= 4):
            continue
        names = ["fi", "ri", "fo", "ro"]
        d = {"number": num,
             "fi_allele": m_fi.group(1).upper(),
             "ri_allele": m_ri.group(1).upper()}
        for name, (p5, seq, p3, tm) in zip(names, lines[:4]):
            d[name] = seq
            d[name + "_tm"] = int(tm)
            d[name + "_p5"] = int(p5)       # positions in the input sequence (1-based)
            d[name + "_p3"] = int(p3)
        sizes = dict((a.upper(), int(n)) for a, n in
                     re.findall(r"Product size for (\w+) allele: (\d+)", block))
        d["product_sizes"] = sizes
        m_outer = re.search(r"Product size of two outer primers: (\d+)", block)
        d["outer_size"] = int(m_outer.group(1)) if m_outer else None
        designs.append(d)
    return designs


def primer_pairs(design, derived_allele):
    """
    Return the two pairs that are checked in Primer-BLAST:
      ("outer", forward outer, reverse outer)
      ("positive", ...)  the inner primer of the derived allele with the
                         outer primer of the opposite direction.
      ("ancestral", ...) the inner primer of the other allele (Allele 1) with the
                         outer primer of the opposite direction.
    Primer1 chooses in each output which allele gets the forward inner primer,
    so the pairs are found from the alleles it writes, not from a fixed order.
    Together the three pairs check all 4 primers and every product of the reaction.
    """
    derived = (derived_allele or "").strip().upper()[:1]
    pairs = [("outer", design["fo"], design["ro"])]
    if derived == design["fi_allele"]:
        pairs.append(("positive", design["fi"], design["ro"]))
        pairs.append(("ancestral", design["fo"], design["ri"]))
    elif derived == design["ri_allele"]:
        pairs.append(("positive", design["fo"], design["ri"]))
        pairs.append(("ancestral", design["fi"], design["ro"]))
    return pairs


def primer_blast_url(left, right, region_length=OUTER_REGION_LENGTH, **settings):
    """Build a Primer-BLAST address with both primers and all settings filled in."""
    s = dict(DEFAULT_SETTINGS)
    s.update(settings)
    params = [
        ("PRIMER_LEFT_INPUT", left),
        ("PRIMER_RIGHT_INPUT", right),
        ("SEARCH_SPECIFIC_PRIMER", "on"),
        ("PRIMER_SPECIFICITY_DATABASE", s["database"]),
        ("ORGANISM", s["organism"]),
        ("TOTAL_PRIMER_SPECIFICITY_MISMATCH", s["total_mismatch"]),
        ("PRIMER_3END_SPECIFICITY_MISMATCH", s["end3_mismatch"]),
        ("MISMATCH_REGION_LENGTH", region_length),
        ("TOTAL_MISMATCH_IGNORE", s["ignore_mismatch"]),
        ("MAX_TARGET_SIZE", s["max_target_size"]),
        ("NEWWIN", "on"),
    ]
    return PRIMER_BLAST_URL + "?" + urlencode(params)


def pair_url(kind, left, right, **settings):
    region = OUTER_REGION_LENGTH if kind == "outer" else POSITIVE_REGION_LENGTH
    return primer_blast_url(left, right, region_length=region, **settings)
