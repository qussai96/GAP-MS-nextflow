# Proposal draft: GAP-MS proteogenomic annotation assessment

**Proposed working name:** gapms (subject to community agreement).

**Purpose:** Map experimentally identified peptides to a genome and evaluate
provided gene models using GAP-MS/PepLocus. Preserve peptide identification quality
and source provenance, retain mapping tracks, and generate annotation scores and
review candidates. RNA-seq alignment evidence is optional.

**Inputs:** One assembly; one or more peptide identification files described by a
samplesheet; optional GTF/GFF annotations and sorted RNA-seq BAM. The analysis pools
peptide evidence for the common assembly, retaining source records. It does not
estimate a pooled identification FDR or claim that peptide compatibility validates
every boundary of a gene model.

**Scope for discussion:** Should this be a separate pipeline or a contribution to
an existing nf-core proteomics/proteogenomics workflow? The repository also contains
optional Helixer/Tiberius, Casanovo, FragPipe and pyVARUS preparation branches. The
community should decide which belong in the initial supported scope.

**Current evidence:** Real native/Apptainer core execution, synthetic regression
fixtures with known peptide mappings, and full carrot comparisons against direct
GAP-MS. Optional upstream branches have explicit command-contract tests, with live
GPU/licensed execution still requiring validation.

**Requested collaboration:** Scope review, maintainers, a redistributable public
biological test dataset, tool packaging/container review, and scientific review of
annotation-support interpretation. Publication and community acceptance remain
separate from local lint/test success.
