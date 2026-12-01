This tool designs primers for Tetra-primer ARMS-PCR.

It runs **offline**. No network connection is needed.

The design engine (`primer1_engine.py`) is a Python port of **Primer1** by Xiayi Ke and Andrew Collins (University of Southampton).
The original Java source is at https://primer1.soton.ac.uk/primer1_source/ and the web service is at https://primer1.soton.ac.uk/primer1.html

The port was checked against the original Java program on 600 random test inputs, and the output was identical on every one, character for character.

You can mark the SNP in the sequence with square brackets, e.g. `...ACG[T]GCA...` (the format yDNA_tool produces). The SNP position and Allele 1 are then filled in automatically.

**Check in the whole genome (NCBI Primer-BLAST):** after the primers are found, choose an OUTPUT number and press
"Outer pair" or "Positive pair". The browser opens Primer-BLAST with both primers and the settings already filled in:
Homo sapiens, RefSeq representative genomes, at least 2 mismatches (2 at the 3' end), maximum unintended product 2000.
The 3' region is 5 bases for the outer pair and 2 for the positive pair, because the inner primer carries a deliberate mismatch near its 3' end.
The positive pair is the inner primer of Allele 2 (the derived allele) with the outer primer of the other direction.
Press "Get Primers" in the browser to run it (this part needs a network connection).

References:
- Collins A, Ke X. Primer1: Primer Design Web Service for Tetra-Primer ARMS-PCR. The Open Bioinformatics Journal, 2012, 6:55-58.
- Ye S, Dhillon S, Ke X, Collins AR, Day INM. An efficient procedure for genotyping single nucleotide polymorphisms. Nucleic Acids Research, 2001, 29(17):E88.

**Hebrew / English interface:** the button at the side of the window switches the language (the choice is saved).
Hebrew is shown right-to-left with the regular Python (Tk 8.6) on Windows and Linux, using
[`tk_hebrew_fix.py`](https://github.com/sgbmzm/tk_hebrew_fix) (a copy of it is in this repository). No special Python or Tk 9.1 is needed.

**Version:** `app_version.py`. The build (`.github/workflows/build_primer1_GUI_for_all_systems.yml`) runs only by hand:
a normal run updates the `auto-build` release; an "official" run creates the release `vX.Y.Z` and never overwrites an existing one
(raise `APP_VERSION` first).
