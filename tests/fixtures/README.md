# Synthetic smoke fixtures

These files were generated for pipeline testing and are distributed under the
repository MIT license. They are not experimental mass spectrometry data.

The 48-base `chr1` sequence encodes known short peptide sequences. The reference
GTF and alternative GFF3 describe the same CDS with different source/model labels.
`peptides.tsv` has three sequences: ACDEFGK, ACDEFGH and CDEFGK. All three map;
two enter the default tryptic analysis, and all three enter non-tryptic analysis.
Identification q-values are test values used to verify metadata retention.

These fixtures provide exact expected outcomes for offline regression tests. They
do not replace biological validation or the public full-test dataset required for
community submission.
