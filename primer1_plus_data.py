"""Primer1 Plus: ready sequences for primer design - chromosome Y (GRCh38/hg38) and mitochondria (rCRS).

Data (folder data/, built by tools/build_data.py):
  chrY_GRCh38.seq.gz  - chromosome Y, GRCh38 (NC_000024.10), from yDNA_tool
  y_snps_hg38.zip     - Y SNP names and hg38 positions (from Msnps_hg38.vcf.gz of y-mt-dna-analyzer / YBrowse)
  mt_tree.tsv.gz      - mitochondrial tree: branch, parent branch, mutations (YFull MTree, from y-mt-dna-analyzer)
  rCRS_NC_012920.1.fasta - the mitochondrial reference rCRS (NC_012920.1, 16569 bases), plain FASTA
"""
import gzip
import os
import re
import sys
import zipfile

FLANK = 500          # bases on each side: the window is 1,000 bases with the SNP at position 501
MT_LENGTH = 16569
POS_BUCKET = 100_000


def data_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "data", name)


# ---------------- chromosome Y ----------------
_chry = None


def chry():
    """The Y sequence (bytes, upper case). Loaded on first use (about 57 million bases)."""
    global _chry
    if _chry is None:
        with gzip.open(data_path("chrY_GRCh38.seq.gz"), "rb") as f:
            _chry = f.read()
    return _chry


def _y_zip():
    return zipfile.ZipFile(data_path("y_snps_hg38.zip"))


def _name_key(name):
    k = re.sub(r"[^A-Z0-9]", "", name.upper())[:3]
    return (k + "__")[:3]


def y_by_position(pos):
    """SNPs known at an hg38 position: list of (pos, ref, alt, names)."""
    out = []
    try:
        with _y_zip() as z:
            text = z.read(f"by_pos/{pos // POS_BUCKET:04d}.tsv").decode()
    except KeyError:
        return out
    key = f"{pos}\t"
    for line in text.splitlines():
        if line.startswith(key):
            p, ref, alt, names = line.split("\t")
            out.append((int(p), ref, alt, names.replace(";", ", ")))
    return out


def y_by_name(name):
    """SNPs with this name (case does not matter): list of (pos, ref, alt, names)."""
    name = name.strip()
    try:
        with _y_zip() as z:
            text = z.read(f"by_name/{_name_key(name)}.tsv").decode()
    except KeyError:
        return []
    want = name.upper()
    positions = sorted({int(line.split("\t")[1]) for line in text.splitlines()
                        if line.split("\t")[0].upper() == want})
    out = []
    for p in positions:
        out.extend(r for r in y_by_position(p) if want in [n.strip().upper() for n in r[3].split(",")])
    return out


def y_other_allele(pos, ref, alt):
    """Allele 2: the allele that is not in the GRCh38 sequence at this position.
    (GRCh38 Y comes from an R1b man, so for some SNPs the sequence has the derived allele.)"""
    base = chr(chry()[pos - 1])
    if alt != base:
        return alt
    return ref


def y_window(pos):
    """1,000 bases around an hg38 position, the SNP marked [X]. Returns (text, base, n_count)."""
    seq = chry()
    if not 1 <= pos <= len(seq):
        raise ValueError(f"position must be between 1 and {len(seq):,}")
    start, end = max(1, pos - FLANK), min(len(seq), pos + FLANK - 1)
    left = seq[start - 1:pos - 1].decode()
    base = chr(seq[pos - 1])
    right = seq[pos:end].decode()
    text = left + "[" + base + "]" + right
    return text, base, text.count("N")


# ---------------- mitochondria ----------------


_rcrs = None


def rcrs():
    """rCRS, 16569 bases (position 3107 is N)."""
    global _rcrs
    if _rcrs is None:
        with open(data_path("rCRS_NC_012920.1.fasta"), encoding="ascii") as f:
            _rcrs = "".join(line.strip() for line in f if not line.startswith(">")).upper()
        if len(_rcrs) != MT_LENGTH:
            raise ValueError("bad rCRS length")
    return _rcrs


def mt_window(pos):
    """1,000 bases around an rCRS position, the SNP marked [X]. The mitochondria is circular: wraps 16569 -> 1."""
    seq = rcrs()
    if not 1 <= pos <= MT_LENGTH:
        raise ValueError(f"position must be between 1 and {MT_LENGTH}")
    i = pos - 1
    left = "".join(seq[(i - k) % MT_LENGTH] for k in range(FLANK, 0, -1))
    right = "".join(seq[(i + k) % MT_LENGTH] for k in range(1, FLANK))
    base = seq[i]
    return left + "[" + base + "]" + right, base, (left + base + right).count("N")


_MUT = re.compile(r"^!*([ACGT])(\d+)([ACGT])!*$")
_tree = None


def mt_tree():
    """{branch name upper: (branch name, parent, [mutation tokens])}"""
    global _tree
    if _tree is None:
        _tree = {}
        with gzip.open(data_path("mt_tree.tsv.gz"), "rt", encoding="utf-8") as f:
            for line in f:
                parts = line.rstrip("\n").split("\t")
                if len(parts) == 3 and parts[0]:
                    muts = [m.strip() for m in parts[2].split(",") if m.strip()]
                    _tree[parts[0].upper()] = (parts[0], parts[1], muts)
    return _tree


def parse_mutation(token):
    """'T16519C' / '16519C' / '!G15649A' -> (pos, from, to) or None. A bare position '16519' -> (pos, None, None)."""
    t = token.strip().upper()
    m = _MUT.match(t)
    if m:
        return int(m.group(2)), m.group(1), m.group(3)
    m = re.match(r"^(\d+)([ACGT])$", t)
    if m:
        return int(m.group(1)), None, m.group(2)
    if t.isdigit():
        return int(t), None, None
    return None


def mt_other_allele(pos, frm, to):
    """The allele that is not in rCRS at this position (for Allele 2)."""
    base = rcrs()[pos - 1]
    if to and to != base:
        return to
    if frm and frm != base:
        return frm
    return ""


def mt_branches_with(pos, alt=None, limit=12):
    """Branches whose mutations include this position (and this new base, if given)."""
    out = []
    for name, parent, muts in mt_tree().values():
        for m in muts:
            p = parse_mutation(m)
            if p and p[0] == pos and (alt is None or p[2] == alt):
                out.append(name)
                break
        if len(out) >= limit:
            break
    return out
