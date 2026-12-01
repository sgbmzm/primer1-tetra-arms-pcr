"""Primer1 Plus: checks after Primer1 designed primers.

1. Known mutations near the primers ("nearby mutations"), using the YFull trees of chromosome Y and of
   the mitochondria. Works for a ready sequence and for a pasted one: the sequence is first located
   in chromosome Y (hg38) or in the mitochondria (rCRS).
   Levels:
     certain  - every man/woman of the tested group has a different base here than the sequence
                (the group is the branch just above the tested SNP)
     equiv    - an SNP of the tested branch itself (equivalent): the derived carriers differ here
     group    - an SNP of a sub-branch inside the tested group: some of the tested people differ
     other    - an SNP of a branch outside the tested group (or no tested branch was found)
   Severity: "high" (certain/equiv/large sub-branch in the last 5 bases at the 3' end),
             "medium" (certain/equiv elsewhere, sub-branch at the 3' end), "info" (the rest).

2. A partial local BLAST: each primer is searched (both strands, up to 2 mismatches) in all of
   chromosome Y and in the regions of chromosome X that are very similar to Y. Pairs of binding sites
   that could make another product are listed. NOT a whole-genome check (use Primer-BLAST for that).
"""
import gzip
import re

import primer1_plus_data as pdata

END3 = 5                 # the 3' end: the last 5 bases
GROUP_HIGH = 0.05        # a sub-branch with at least 5% of the group's branches counts as large
GROUP_MEDIUM = 0.01      # ... at least 1%: worth a look at the 3' end
COMMON_FRACTION = 0.005  # a branch with at least 0.5% of all the branches of the tree counts as common
HOT_COUNT = 10           # a place that mutated in at least 10 branches (mostly mitochondria) is a "hot" place
MAX_MISMATCH = 2
MAX_PRODUCT = 3000

_COMP = str.maketrans("ACGTNRYKMSWBDHV", "TGCANYRMKSWVHDB")


def revcomp(s):
    return s.translate(_COMP)[::-1]


# ======================= trees =======================
class Tree:
    """names, parent, size (branches below incl. itself), depth, by_pos {pos: [(branch, from, to)]}, ref."""

    def __init__(self, names, parent, by_pos, ref):
        self.names, self.parent, self.by_pos, self.ref = names, parent, by_pos, ref
        n = len(names)
        self.depth = [0] * n
        order = sorted(range(n), key=lambda i: self._depth(i))
        self.size = [1] * n
        for i in reversed(order):
            if parent[i] >= 0:
                self.size[parent[i]] += self.size[i]
        self.index = {nm.upper(): i for i, nm in enumerate(names)}
        self._anc_cache = {}

    def _depth(self, i):
        d, j = 0, i
        while self.parent[j] >= 0:
            j = self.parent[j]
            d += 1
        self.depth[i] = d
        return d

    def ancestors(self, i):
        """The branch and all the branches above it (a set)."""
        s = self._anc_cache.get(i)
        if s is None:
            s, j = set(), i
            while j >= 0:
                s.add(j)
                j = self.parent[j]
            if len(self._anc_cache) > 5000:
                self._anc_cache.clear()
            self._anc_cache[i] = s
        return s

    def group_base(self, node, pos, seq_base):
        """The base that every member of `node` has at pos, given the reference base there."""
        muts = self.by_pos.get(pos, ())
        ref_anc, node_anc = self.ancestors(self.ref), self.ancestors(node)
        on_ref = sorted((m for m in muts if m[0] in ref_anc), key=lambda m: self.depth[m[0]])
        base = on_ref[0][1] if on_ref else seq_base          # the base at the root of the tree
        on_node = sorted((m for m in muts if m[0] in node_anc), key=lambda m: self.depth[m[0]])
        return on_node[-1][2] if on_node else base


_trees = {}


def y_tree():
    if "Y" not in _trees:
        names, parent, by_pos, ref, version = [], [], {}, 0, ""
        with gzip.open(pdata.data_path("y_tree.tsv.gz"), "rt", encoding="utf-8") as f:
            for line in f:
                c = line.rstrip("\n").split("\t")
                if c[0] == "S":
                    by_pos.setdefault(int(c[1]), []).append((int(c[2]), c[3], c[4]))
                elif c[0] == "B":
                    names.append(c[2])
                    parent.append(int(c[3]))
                elif c[0] == "R":
                    ref = int(c[1])
                elif c[0] == "V":
                    version = c[1]
        t = Tree(names, parent, by_pos, ref)
        t.version = version
        _trees["Y"] = t
    return _trees["Y"]


def mt_tree():
    if "MT" not in _trees:
        raw = pdata.mt_tree()
        keys = list(raw)
        idx = {k: i for i, k in enumerate(keys)}
        names = [raw[k][0] for k in keys]
        parent = [idx.get((raw[k][1] or "").upper(), -1) for k in keys]
        by_pos = {}
        for i, k in enumerate(keys):
            for tok in raw[k][2]:
                m = pdata.parse_mutation(tok)
                if m and m[1] and m[2]:
                    by_pos.setdefault(m[0], []).append((i, m[1], m[2]))
        _trees["MT"] = Tree(names, parent, by_pos, idx.get("H2A2A1", 0))
    return _trees["MT"]


def tree_of(chrom):
    return y_tree() if chrom == "Y" else mt_tree()


# ======================= where is the sequence =======================
class Location:
    """chrom 'Y' or 'MT'; genome(i) = the genome position of base i (1-based) of the sequence; strand +1/-1."""

    def __init__(self, chrom, start, strand, length):
        self.chrom, self.start, self.strand, self.length = chrom, start, strand, length

    def genome(self, i):
        if self.strand == 1:
            g = self.start + i - 1
        else:
            g = self.start + self.length - i
        if self.chrom == "MT":
            g = (g - 1) % pdata.MT_LENGTH + 1
        return g

    def plus_base(self, base):
        """A base of the sequence, as it is on the + strand of the genome."""
        return base if self.strand == 1 else base.translate(_COMP)

    def describe(self):
        a, b = self.genome(1), self.genome(self.length)
        name = "chromosome Y (hg38)" if self.chrom == "Y" else "mitochondria (rCRS)"
        strand = "" if self.strand == 1 else ", reverse strand"
        return f"{name} {min(a, b):,}-{max(a, b):,}{strand}"


def _find(hay, needle):
    """Positions (0-based) of needle in hay, at most 2."""
    out, i = [], hay.find(needle)
    while i >= 0 and len(out) < 2:
        out.append(i)
        i = hay.find(needle, i + 1)
    return out


def locate(seq):
    """Find a sequence (A/C/G/T, up to a few thousand bases) in chromosome Y or the mitochondria.
    First exactly; otherwise by three anchors of 30 bases that agree on the same place. None if not found."""
    seq = re.sub(r"[^ACGTN]", "", seq.upper())
    L = len(seq)
    if L < 40:
        return None
    mt = pdata.rcrs()
    mt2 = mt + mt[:L]
    y = pdata.chry()
    for strand, s in ((1, seq), (-1, revcomp(seq))):
        hits = _find(mt2, s)
        if len(hits) == 1:
            return Location("MT", hits[0] + 1, strand, L)
        hits = _find(y, s.encode())
        if len(hits) == 1:
            return Location("Y", hits[0] + 1, strand, L)
    # anchors: begin, middle, end (some bases of the sequence may differ from the reference)
    A = 30
    offsets = [0, L // 2 - A // 2, L - A]
    for strand, s in ((1, seq), (-1, revcomp(seq))):
        for chrom, hay, enc in (("MT", mt2, False), ("Y", y, True)):
            starts = []
            for off in offsets:
                part = s[off:off + A]
                if "N" in part:
                    continue
                h = _find(hay, part.encode() if enc else part)
                if len(h) == 1:
                    starts.append(h[0] - off)
            if len(starts) >= 2 and len(set(starts)) == 1:
                return Location(chrom, starts[0] + 1, strand, L)
    return None


# ======================= the tested branch =======================
def tested_branch(loc, snp_index, allele1, allele2, hint=None):
    """The tree branch of the tested SNP: (branch, group) or (None, None).
    The group is the branch above it: the people who are tested are in it (derived or not).
    hint: a branch name the user chose (a mitochondrial branch). A mitochondrial mutation that appears
    in several branches, with no hint, has no tested branch (it is not known which group is tested)."""
    t = tree_of(loc.chrom)
    g = loc.genome(snp_index)
    alleles = {loc.plus_base(a) for a in (allele1, allele2) if a}
    cands = [m for m in t.by_pos.get(g, ()) if {m[1], m[2]} == alleles] or list(t.by_pos.get(g, ()))
    if not cands:
        return None, None
    hit = None
    if hint:
        h = t.index.get(hint.upper())
        hit = next((m for m in cands if h is not None and m[0] in t.ancestors(h)), None)
    if hit is None:
        if len(cands) > 1 and loc.chrom == "MT":
            return None, None
        hit = max(cands, key=lambda m: t.size[m[0]])
    b = hit[0]
    return b, t.parent[b] if t.parent[b] >= 0 else b


def adapt_window(window_text, allele2, hint=None):
    """A ready sequence: change every base where the whole tested group differs from the reference,
    so the primers are designed on the sequence these people really have.
    Returns (text, allele2, changed positions [(genome pos, from, to)], branch name, group name)."""
    seq = window_text.replace("[", "").replace("]", "")
    snp_index = window_text.index("[") + 1
    loc = locate(seq)
    if loc is None:
        return window_text, allele2, [], None, None
    t = tree_of(loc.chrom)
    allele1 = seq[snp_index - 1]
    b, grp = tested_branch(loc, snp_index, allele1, allele2, hint)
    if b is None:
        return window_text, allele2, [], None, None
    out, changed = list(seq), []
    for i in range(1, len(seq) + 1):
        if i == snp_index:
            continue
        g = loc.genome(i)
        if g not in t.by_pos:
            continue
        plus = loc.plus_base(seq[i - 1])
        gb = t.group_base(grp, g, plus)
        if gb != plus:
            out[i - 1] = loc.plus_base(gb)          # same translation back to the sequence strand
            changed.append((g, plus, gb))
    # the tested SNP: Allele 1 = the base of the group (ancestral), Allele 2 = the derived base
    g = loc.genome(snp_index)
    m = next((m for m in t.by_pos.get(g, ()) if m[0] == b), None)
    if m:
        out[snp_index - 1] = loc.plus_base(m[1])
        allele2 = loc.plus_base(m[2])
    text = "".join(out)
    text = text[:snp_index - 1] + "[" + text[snp_index - 1] + "]" + text[snp_index:]
    return text, allele2, changed, t.names[b], t.names[grp]


# ======================= nearby mutations =======================
def _primer_region(p5, p3):
    """Sequence indexes covered by a primer, and the indexes of its 3' end."""
    lo, hi = min(p5, p3), max(p5, p3)
    cover = range(lo, hi + 1)
    end3 = set(range(p3 - END3 + 1, p3 + 1)) if p3 >= p5 else set(range(p3, p3 + END3))
    return cover, end3


def y_names_at(pos):
    try:
        return ", ".join(r[3] for r in pdata.y_by_position(pos))
    except Exception:
        return ""


def nearby_mutations(seq, design, snp_index, allele1, allele2, loc=None, hint=None):
    """Findings for one Primer1 design (from primer_blast_link.parse_outputs, with the positions).
    Returns (loc, branch name, group name, findings). Each finding is a dict:
      primer, primer_name, index (in the sequence), genome, dist3 (0 = the 3' base, None = not in the 3' end),
      level (certain/equiv/group/other), severity (high/medium/info), branch, size, names, seq_base, other_base"""
    seq = re.sub(r"[^ACGTN]", "", seq.upper())
    loc = loc or locate(seq)
    if loc is None:
        return None, None, None, []
    t = tree_of(loc.chrom)
    b, grp = tested_branch(loc, snp_index, allele1, allele2, hint)
    target_g = loc.genome(snp_index)
    grp_size = t.size[grp] if grp is not None else 0
    findings = []
    for key, label in (("fi", "Forward inner"), ("ri", "Reverse inner"), ("fo", "Forward outer"), ("ro", "Reverse outer")):
        if key + "_p5" not in design:
            continue
        cover, end3 = _primer_region(design[key + "_p5"], design[key + "_p3"])
        p3 = design[key + "_p3"]
        for i in cover:
            if i < 1 or i > len(seq):
                continue
            g = loc.genome(i)
            if g == target_g or g not in t.by_pos:
                continue
            plus = loc.plus_base(seq[i - 1])
            dist3 = abs(p3 - i) if i in end3 else None
            entries = []
            if grp is not None:
                gb = t.group_base(grp, g, plus)
                if gb != plus:
                    entries.append(("certain", None, gb))
                grp_anc = t.ancestors(grp)
                for (br, frm, to) in t.by_pos[g]:
                    if br == b:
                        entries.append(("equiv", br, to))
                    elif br != grp and grp in t.ancestors(br) and br not in grp_anc:
                        entries.append(("group", br, to))
            others = [m for m in t.by_pos[g] if not any(e[1] == m[0] for e in entries)]
            if grp is not None:
                grp_anc = t.ancestors(grp)
                others = [m for m in others if grp not in t.ancestors(m[0]) and m[0] not in grp_anc]
            for (br, frm, to) in others:
                entries.append(("other", br, to))
            for level, br, other_base in entries:
                size = t.size[br] if br is not None else grp_size
                if level in ("certain", "equiv"):
                    sev = "high" if dist3 is not None else "medium"
                elif level == "group":
                    frac = size / grp_size if grp_size else 0
                    if dist3 is not None:
                        sev = "high" if frac >= GROUP_HIGH else ("medium" if frac >= GROUP_MEDIUM else "info")
                    else:
                        sev = "medium" if frac >= GROUP_HIGH else "info"
                else:
                    common = size >= COMMON_FRACTION * len(t.names) or len(t.by_pos[g]) >= HOT_COUNT
                    sev = "medium" if (dist3 is not None and common) else "info"
                findings.append(dict(
                    primer=key, primer_name=label, index=i, genome=g, dist3=dist3, level=level, severity=sev,
                    branch=t.names[br] if br is not None else t.names[grp], size=size,
                    names=y_names_at(g) if loc.chrom == "Y" else "",
                    seq_base=plus, other_base=other_base))
    # "other" findings from very many branches at one place: keep one line per place
    merged, seen = [], {}
    for f in findings:
        if f["level"] != "other":
            merged.append(f)
            continue
        k = (f["primer"], f["genome"])
        if k in seen:
            seen[k]["count"] += 1
            seen[k]["size"] = max(seen[k]["size"], f["size"])
            continue
        f["count"] = 1
        seen[k] = f
        merged.append(f)
    order = {"high": 0, "medium": 1, "info": 2}
    merged.sort(key=lambda f: (order[f["severity"]], f["primer"], f["index"]))
    return (loc, t.names[b] if b is not None else None, t.names[grp] if grp is not None else None, merged)


def worst(findings):
    for s in ("high", "medium"):
        if any(f["severity"] == s for f in findings):
            return s
    return "info" if findings else None


# ======================= partial local BLAST (chromosome Y + X regions similar to Y) =======================
_x = None


def x_regions():
    """[(start, sequence bytes)] of the X regions that are very similar to Y (empty if the file is missing)."""
    global _x
    if _x is None:
        _x = []
        try:
            with gzip.open(pdata.data_path("chrX_Y_similar.seq.gz"), "rt") as f:
                start = None
                for line in f:
                    line = line.strip()
                    if line.startswith(">"):
                        start = int(line.split(":")[1].split("-")[0])
                    elif line and start:
                        _x.append((start, line.upper().encode()))
        except OSError:
            pass
    return _x


def _search(primer, segments):
    """Sites of a primer with up to MAX_MISMATCH mismatches, both strands.
    segments: [(chrom, start, bytes)]. Returns [(chrom, pos of the primer's 3' base, strand, mismatches, mm in 3' end)].
    strand +1: the primer extends to the right (higher positions)."""
    primer = primer.upper()
    L = len(primer)
    k = L // (MAX_MISMATCH + 1)
    out = set()
    for strand, pat in ((1, primer), (-1, revcomp(primer))):
        patb = pat.encode()
        seeds = [(j * k, patb[j * k:(j + 1) * k]) for j in range(MAX_MISMATCH + 1)]
        for chrom, seg_start, seg in segments:
            starts = set()
            for off, seed in seeds:
                j = seg.find(seed)
                while j >= 0:
                    s = j - off
                    if 0 <= s <= len(seg) - L:
                        starts.add(s)
                    j = seg.find(seed, j + 1)
            for s in starts:
                win = seg[s:s + L]
                mm = [j for j in range(L) if win[j] != patb[j]]
                if len(mm) > MAX_MISMATCH:
                    continue
                if strand == 1:
                    pos3 = seg_start + s + L - 1
                    mm3 = sum(1 for j in mm if j >= L - END3)
                else:
                    pos3 = seg_start + s
                    mm3 = sum(1 for j in mm if j < END3)
                out.add((chrom, pos3, strand, len(mm), mm3))
    return sorted(out)


def local_blast(design, loc=None, progress=None):
    """Search the 4 primers of a design in chromosome Y and the X regions similar to Y.
    Returns dict: sites {primer: [...]}, products [(primer a, site a, primer b, site b, size)], x_bases."""
    segments = [("Y", 1, pdata.chry())] + [("X", s, b) for s, b in x_regions()]
    sites = {}
    for key in ("fo", "ro", "fi", "ri"):
        if progress:
            progress(key)
        sites[key] = _search(design[key], segments)
    # binding sites: no mismatch in the 3' end
    binding = [(key, s) for key, lst in sites.items() for s in lst if s[4] == 0]
    products = []
    for ka, a in binding:
        if a[2] != 1:
            continue
        for kb, b in binding:
            if b[2] != -1 or b[0] != a[0]:
                continue
            size = b[1] - a[1] + 1
            if 0 < size <= MAX_PRODUCT:
                products.append((ka, a, kb, b, size))
    expected = None
    if loc is not None:
        expected = {loc.genome(design[k + "_p3"]) for k in ("fo", "ro", "fi", "ri") if k + "_p3" in design}
    return dict(sites=sites, products=sorted(products, key=lambda p: (p[0][0], p[4])),
                x_bases=sum(len(b) for _, b in x_regions()), expected=expected)
