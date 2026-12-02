# Changelog

Version numbers: MAJOR.MINOR.PATCH (the number is kept only in `app_version.py`).
- MAJOR - the primer design method changed.
- MINOR - a new feature, or a change that may change results in some cases.
- PATCH - a fix that changes no design result (text, display, technical problems).

Fixed download links to the newest official version: see "Download" in [README.md](README.md).

## Planned / open
- A build for Raspberry Pi (32-bit or 64-bit) - not decided yet.

## 2.3.1 - 2026-12-02
- Ready sequence at a place with no known SNP (for example a mitochondrial position with no known mutation):
  Allele 2 stays open to fill by hand, and the label above the box is short.

## 2.3.0 - 2026-12-02
The first official version under the name Primer1 Tetra-ARMS PCR (formerly `primer1_GUI`).

Interface
- Hebrew / English interface (the choice is saved), Hebrew shown with [tk_hebrew_fix](https://github.com/sgbmzm/tk_hebrew_fix)
  from PyPI (0.6 or newer, the newest at each build): right-to-left message boxes on Windows, help and reports
  wrapped to the window width, no jumping lines.
- Built-in help window (English / Hebrew).
- Advanced parameters locked and hidden by default; a checkbox unlocks them (the text explains when to change them).
  While locked, the general fields take one compact row.
- Normal window size at start (the size is remembered); results box wraps between words.

Ready sequences (offline)
- Buttons for chromosome Y (GRCh38/hg38) and the mitochondria (rCRS, a separate file `data/rCRS_NC_012920.1.fasta`):
  the 1,000 bases around a SNP chosen by position or name (Y), or by position, mutation or branch (mitochondria),
  with Allele 1 and Allele 2 filled in.
- The window is adapted to the tested branch with the YFull trees (YTree, MTree): differences of the whole group from
  the reference are corrected.
- A ready sequence cannot be edited; its name is shown above the box; Clear button next to the Y / MT buttons.
  With [X] in the sequence, the SNP position and Allele 1 are locked; Allele 2 is checked (A/C/G/T, not Allele 1).
- The reference sequences were checked once against NCBI and UCSC (`tools/verify_result.md`).

Checks after the results
- Warning about known mutations near the primers (YFull trees), by level and severity.
- Partial local check (button): other matches of the primers in chromosome Y and in the X regions similar to Y.
- Whole-genome check: three NCBI Primer-BLAST buttons (outer pair, positive pair, ancestral pair), with a guide to
  reading the results (English / Hebrew).
- Results are cleared when the sequence changes.

Temperatures
- The Primer1 Tm is kept as on its site; beside it, `| real ~` - an estimate for a real reaction (SantaLucia values
  with magnesium), and after each OUTPUT a suggested annealing range and warnings (outer primers stronger than the
  inner ones, uneven primers, all very strong, weak).
- Reaction settings (Mg, dNTPs, primer concentrations) saved locally; changing them updates the estimates.

Build
- Unofficial build: Windows x64 + Linux x64 only, to the release `auto-build` (replaced each time).
- Official build: release `vX.Y.Z` (Latest), Windows, Linux and Mac; never overwritten.
- No order numbers or version numbers in the file names, so the "latest" links stay fixed.
