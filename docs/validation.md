# Validation

Validation is performed with real Nextflow and GAP-MS, plus a separate set of
explicit upstream command-contract stand-ins. Logs and full datasets are retained
outside the repository; generated analysis files are not tracked.

## Recorded execution: 1 December 2026

- Linux x86_64; real GAP-MS 1.4.1 source commit `3f4e8f0`, PepLocus 0.7.0.
- Native regression matrix: Nextflow 26.04.6 and 26.10.7. The suite contains
  30 tests, including helper tests and real Nextflow/GAP-MS integration tests.
  Native execution used Python 3.10 and the isolated Java 25 runtime.
  Coverage includes content-based cache invalidation, standard samplesheets and
  sample identity preservation.
- A real Apptainer run with Nextflow 26.10.7 completed all three core processes.
  Native and Apptainer smoke outputs matched byte-for-byte across the five
  scientific files checked below. The source-built SIF SHA-256 was
  `cea72bf3694fafeae95046a706a114c4250545d3329171186538796b0d3b5b1a`.
- The migrated full carrot reference workflow completed through Nextflow. Mapping and assessment
  summary sections matched the independent direct GAP-MS run. All five checked
  scientific files were byte-identical: `peptides.bed`, `peptides.tryptic.bed`,
  `all_proteins_scores.tsv`, `supported_genes.gtf` and
  `diagnostics/mapping/mapped_peptides.tsv`.
- Carrot: 236,625 of 236,631 peptide sequences mapped, producing 425,395 mapping
  rows. Default analysis used 230,811 tryptic sequences, including 194,522 uniquely
  placed sequences. There were 61,580 annotation models.

Checks cover metadata and q-value retention, non-tryptic mode, mapping without
annotations, multi-annotation consensus, gzip content without a suffix, custom
peptide columns, repeated peptide inputs, mzTab, paths with spaces/apostrophes,
explicit and automatic BAM indexing, cache reuse, source/runtime changes, changed
inputs with preserved size/timestamps, invalid inputs and failure propagation.
Unsafe shell-control filename characters are rejected before task execution.

Validation logs, complete outputs, comparisons and the tested SIF are retained in
`../developemet/gapms_nfcore_migration/` in the validation workspace. The machine-readable
carrot comparison is `carrot-comparison.json`; test logs include `regression-final.log`,
`regression2604.log` and `regression2604-targeted.log`. The earlier minimum-version
run needed a targeted rerun after correcting a stale process-name expectation.
No generated dataset or binary container is committed to this repository.

## Reproduce the checks

```bash
python -m unittest discover -s tests -p test_helpers.py -v
GAPMS_RUN_INTEGRATION=1 GAPMS_TEST_ARTIFACTS=/scratch/gapms-tests \
  python -m unittest discover -s tests -v
```

`NEXTFLOW_BIN` selects the Nextflow executable. Without
`GAPMS_RUN_INTEGRATION=1`, integration tests are reported as skipped, not verified.

The fixtures are synthetic and small, with known translated peptide sequences.
Integration tests check scientific content, actual runtime versions and Nextflow
trace status. Command contracts use `tests/contracts/tool.py` only for optional
upstream tools; downstream GAP-MS remains real.

## Scope and limitations

- Native and Apptainer core workflows receive real execution tests on Linux x86_64.
- Docker, macOS, ARM, WSL and a live SLURM cluster require their own platform tests.
- Helixer/Tiberius inference, Casanovo model inference, FragPipe licensed MS search,
  Thermo RAW decoding and RNA reconstruction receive command-contract coverage.
  This checks orchestration, not the real tools' inference/search accuracy.
- NCBI/SRA downloads and real pyVARUS sampling require network/data budgets and
  are not part of offline smoke tests.
- BAM contract tests use real BAM/index files and actual GAP-MS extraction,
  projection and consensus; reconstruction executables are stand-ins.
- Existing scientific limitations of GAP-MS itself remain applicable, including
  uncalibrated classifier scores and the structural-warning export issue.

Both `containers/gapms.def` and `containers/Dockerfile` build from GAP-MS source
commit `3f4e8f0`, including the gzip reporting fix. Preserve the image digest for
reproducibility; version string 1.4.1 alone does not distinguish the fixed build.
The configured GHCR tag still needs publication and an anonymous pull test.

Clean dependency testing caught user-site Biopython leakage during pip
installation. The Conda recipes now explicitly install Biopython 1.85; clean
provisioning must disable user packages as documented in the usage guide.
A fresh Conda-profile run using Micromamba completed all three core processes
with user packages disabled; its five checked scientific output files matched
the native smoke run byte-for-byte. The host's old classic Conda solver was stopped after an extended solve; its
unrelated `mamba` executable rejected Nextflow's command syntax. These are not
recorded as passing execution profiles.

## nf-core template checks

The migration uses nf-core/tools 4.2.2, nf-schema 3.1.0 and maintained, pinned
nf-core utility subworkflows. Template lint passed with 296 checks, 23 generated
external-template exclusions, zero warnings and zero failures. All template
code-quality hooks passed. Two real nf-test cases verify default tryptic mapping,
non-tryptic mapping and recorded runtime provenance against stored snapshots.
Local template synchronization passed in a disposable Git clone without pushing.
The template-sync workflow is prepared; its GitHub execution has not been tested.

The biological source dataset for the nine crops is ProteomeXchange/PRIDE
**PXD076526**. The submitter confirmed it is awaiting release; PRIDE's anonymous
API returned 404 during validation. No private credentials or biological dataset
are committed. Public full-test hosting, file checksums and redistribution terms
remain requirements before submission. See [submission steps](nfcore_submission.md).
