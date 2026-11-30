This tool designs primers for Tetra-primer ARMS-PCR.

It runs **offline**. No network connection is needed.

The design engine (`primer1_engine.py`) is a Python port of **Primer1** by Xiayi Ke and Andrew Collins (University of Southampton).
The original Java source is at https://primer1.soton.ac.uk/primer1_source/ and the web service is at https://primer1.soton.ac.uk/primer1.html

The port was checked against the original Java program on 600 random test inputs, and the output was identical on every one, character for character.

You can mark the SNP in the sequence with square brackets, e.g. `...ACG[T]GCA...` (the format yDNA_tool produces). The SNP position and Allele 1 are then filled in automatically.

References:
- Collins A, Ke X. Primer1: Primer Design Web Service for Tetra-Primer ARMS-PCR. The Open Bioinformatics Journal, 2012, 6:55-58.
- Ye S, Dhillon S, Ke X, Collins AR, Day INM. An efficient procedure for genotyping single nucleotide polymorphisms. Nucleic Acids Research, 2001, 29(17):E88.
