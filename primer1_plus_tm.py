"""Melting temperature of the 4 primers of a Primer1 OUTPUT in a real PCR reaction.

Primer1 (the original program, and its site) computes Tm with the old nearest-neighbor values of Breslauer
(1986), for 50 mM Na+ only (no magnesium) and 50 nM primer, and for the inner primers as if they matched
the DNA perfectly. Its numbers are kept unchanged in the results, so they are the same as on the Primer1 site.

Here, in addition:
- the nearest-neighbor values of SantaLucia (1998), with the magnesium correction of Owczarzy (2008),
  for a typical 2x master mix (MgCl2, dNTPs and primer concentrations can be changed);
- for the inner primers: Tm on each of the two alleles, with the mismatch that Primer1 puts in them on
  purpose (3rd base from the 3' end) and, on the other allele, the mismatch at the 3' end itself;
- a suggested annealing temperature: a little below the weakest primer, and warnings.
The calculation is done by Biopython (Bio.SeqUtils.MeltingTemp).
"""
from Bio.SeqUtils import MeltingTemp as mt

DEFAULTS = {"mg": 2.5, "dntp": 0.2, "outer_uM": 0.3, "inner_uM": 0.6}
NA_MM = 50.0                # monovalent ions (K+ / Na+) in most mixes
_COMP = str.maketrans("ACGTN", "TGCAN")


def _revcomp(s):
    return s.translate(_COMP)[::-1]


def tm(primer, template_site=None, conc_uM=0.3, mg=2.5, dntp=0.2):
    """Tm of a primer on the DNA. template_site: the sequence the primer should equal (5'->3', same strand
    as the primer), or None for a perfect match."""
    c_seq = template_site.translate(_COMP) if template_site else None
    return mt.Tm_NN(primer, c_seq=c_seq, nn_table=mt.DNA_NN3, Na=NA_MM, Mg=mg, dNTPs=dntp,
                    dnac1=conc_uM * 1000.0, dnac2=0, saltcorr=7)


def design_tm(seq, design, snp_index, allele1, allele2, settings=None):
    """For one Primer1 design: dict with rows [(key, primer1_tm, perfect, on_allele1, on_allele2)],
    weakest, strongest, suggested (low, high) and a list of warning keys."""
    s = dict(DEFAULTS, **(settings or {}))
    seq = seq.upper()
    rows, values = [], []
    for key in ("fo", "ro", "fi", "ri"):
        p = design[key].upper()
        inner = key in ("fi", "ri")
        conc = s["inner_uM"] if inner else s["outer_uM"]
        perfect = tm(p, None, conc, s["mg"], s["dntp"])
        on = [None, None]
        if inner and 1 <= snp_index <= len(seq):
            p5, p3 = design[key + "_p5"], design[key + "_p3"]
            lo, hi = min(p5, p3), max(p5, p3)
            for i, allele in enumerate((allele1, allele2)):
                t = list(seq)
                t[snp_index - 1] = allele
                site = "".join(t)[lo - 1:hi]
                if p3 < p5:
                    site = _revcomp(site)
                if len(site) == len(p):
                    try:
                        on[i] = tm(p, site, conc, s["mg"], s["dntp"])
                    except Exception:
                        on[i] = None
            values += [v for v in on if v is not None] or [perfect]
        else:
            values.append(perfect)
        rows.append((key, design.get(key + "_tm"), perfect, on[0], on[1]))
    weakest, strongest = min(values), max(values)
    outer = [r[2] for r in rows[:2]]
    inner = [v for r in rows[2:] for v in (r[3], r[4]) if v is not None] or [r[2] for r in rows[2:]]
    warnings = []
    if min(outer) - min(inner) >= 2:
        warnings.append("outer_stronger")
    if strongest - weakest >= 5:
        warnings.append("uneven")
    if weakest >= 68:
        warnings.append("all_strong")
    if weakest < 56:
        warnings.append("weak")
    low = round((weakest - 3) * 2) / 2
    high = round((weakest - 1) * 2) / 2
    return dict(rows=rows, weakest=weakest, strongest=strongest, suggested=(low, high),
                warnings=warnings, settings=s)
