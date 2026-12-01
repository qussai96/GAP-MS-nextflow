# Usage

## Standard input interface

Use `--input samplesheet.csv --fasta genome.fa` for peptide evidence pooled against
one assembly. The CSV has `sample,peptides` columns and one unique sample/run ID per
file. Use absolute peptide paths, especially for remote or container execution.
`--gtf genes.gtf` supplies annotations. Each samplesheet sample ID, source file and row is retained in
identification metadata; this pooling does not estimate a new combined FDR.
The original `--peptides`, `--genome_fasta`, annotation list and alias options remain
supported, but cannot conflict with the standard inputs. The pinned nf-schema
plugin validates parameters and samplesheets before analysis. Its first use needs
network access; preinstall/cache it for offline execution.

## Inputs and resource controls

| Parameter                            | Meaning / default                                                                  |
| ------------------------------------ | ---------------------------------------------------------------------------------- |
| `--fasta` / `--genome_fasta`         | Exactly one assembly FASTA, optionally gzipped                                     |
| `--input`                            | CSV samplesheet with `sample,peptides` columns                                     |
| `--gtf`                              | Optional GTF/GFF annotation file, glob or JSON list                                |
| `--peptides`                         | One file, glob or JSON list of peptide TSV/CSV/plain-list/FASTA files              |
| `--annotations`                      | Optional file/glob/JSON list of annotations; multiple inputs enable consensus      |
| `--prediction_gff_file`, `--ref_gtf` | Annotation aliases, combined with `--annotations`; repeated files are rejected     |
| `--rna_seq_bam`                      | Optional single coordinate-sorted `.bam` using the assembly's contig names         |
| `--bam_index`                        | Optional `.bai`/`.csi`; standard adjacent indexes are discovered automatically     |
| `--outdir`                           | Publication root, default `results`                                                |
| `--threads`                          | Requested core analysis CPUs, default 8; bounded by site resource limits           |
| `--non_tryptic`                      | Use all exact placements for analysis, default false                               |
| `--peptide_column`                   | Explicit sequence column for supplied peptide tables                               |
| `--min_length`                       | Minimum peptide length, default 6                                                  |
| `--max_peptide_qvalue`               | Identification-quality threshold, default 0.01                                     |
| `--genetic_code`                     | NCBI translation table, default 1; GAP-MS restricts RNA/consensus modes to table 1 |
| `--rna_library`                      | `unstranded`, `firststrand` or `secondstrand`                                      |
| `--rescue_one_edit`                  | Separate exploratory one-edit rescue, default false                                |
| `--keep_work`                        | Keep GAP-MS internal search intermediates, default false                           |
| `--gapms_container`                  | SIF/ORAS address for Apptainer/Singularity or genuine Docker tag for Docker        |

Use JSON booleans and arrays in `-params-file`. Nextflow options use one dash
(`-resume`, `-work-dir`, `-profile`); pipeline parameters use two. Unknown pipeline
parameters are errors. Input/output paths may contain spaces and apostrophes.
Dollar signs, backticks and tab/newline control characters in staged input paths
are rejected before analysis because Nextflow-generated staging shells do not
safely handle them. This is a declared filename constraint, not silent renaming.

Resource controls belong in a Nextflow config, for example `resources.config`:

```groovy
process.resourceLimits = [cpus: 2, memory: '4 GB', time: '12h']
```

Run with `-c resources.config`. More specific `withName`/`withLabel` selectors can
set individual task requests. The obsolete `--max_cpus`, `--max_memory` and
`--max_time` parameters were removed to follow the current nf-core template.

BAMs and their indexes are staged together. A task-local hard link is made when
possible, with a copy fallback across filesystems, so symlink resolution cannot
separate the BAM from its staged index. An explicitly named index is linked
to the BAM's expected sidecar name in task scratch. Unindexed multi-annotation BAMs can then be indexed by GAP-MS without modifying
the original. Budget disk space for a cross-filesystem copy. Native BAM mode needs StringTie and TransDecoder;
the provided core image recipes include them. BAM preparation/alignment and its
scientific suitability remain the user's responsibility.

## Multiple inputs and resume

Use a JSON params file for lists of annotations or peptide files:

```json
{
  "genome_fasta": "/data/genome.fa",
  "peptides": ["/data/run1.tsv", "/data/run2.tsv"],
  "annotations": ["/data/helixer.gff3", "/data/braker.gtf"],
  "outdir": "results-consensus",
  "threads": 8
}
```

```bash
nextflow run main.nf -params-file analysis.json
nextflow run main.nf -params-file analysis.json -resume
```

Existing results require `-resume` and unchanged parameters, input content and core
software. Otherwise, choose a new output directory. Full SHA-256 input checksums
and content-based task caching detect changes even when sizes and timestamps are
preserved. Hashing large BAM/raw datasets adds startup I/O.

## Profiles and containers

| Profile                     | Behavior                                                           |
| --------------------------- | ------------------------------------------------------------------ |
| default / `native`          | Local executor, installed tools on PATH                            |
| `apptainer` / `singularity` | Containers with automatic input mounts                             |
| `conda` / `mamba`           | Core supplied-peptide workflow and BAM reconstruction dependencies |
| `docker`                    | Docker; provide a genuine Docker GAP-MS image                      |
| `slurm`                     | Scheduler; supply your site's queue/account/resources with `-c`    |
| `gpu`                       | Container GPU passthrough for optional prediction tools            |
| `test`                      | Synthetic inputs, one CPU and 2 GB RAM                             |

Combine profiles, for example `-profile apptainer,slurm,gpu`. GAP-MS uses CPUs;
scheduler GPU allocations must be supplied in your site's configuration. Native
execution uses installed tools; schema validation uses the pinned nf-schema plugin.
Institutional configurations load through the template and can be cached or disabled
with `--custom_config_base null` for offline use.

The old public `qussaiab96/gapms:latest` tag is an ORAS/SIF artifact and predates
the gzip-reporting fix. It is not a suitable Docker image. The new core image is
`ghcr.io/qussai96/gapms-nextflow:1.4.1-3f4e8f0`. Before its first public use, the
maintainer must run the repository's **Publish GAP-MS container** workflow and
make the resulting package public. The workflow builds, tests and then publishes
that exact tag; it is not assumed to be available before publication.

You can build either image locally from source:

```bash
# Docker
docker build -f containers/Dockerfile -t gapms-nextflow:1.4.1-3f4e8f0 .
nextflow run main.nf -profile test,docker \
   --gapms_container gapms-nextflow:1.4.1-3f4e8f0 --outdir smoke-docker

# Apptainer, with a working fakeroot installation
apptainer build --fakeroot gapms-fixed.sif containers/gapms.def
nextflow run main.nf -profile test,apptainer \
   --gapms_container "$PWD/gapms-fixed.sif" --outdir smoke-apptainer
```

Both recipes pin GAP-MS commit `3f4e8f0` and include the RNA tools. Preserve the SIF
or image digest for reproducibility. Other tool images have specific version tags
or immutable digests. Native and core container runtimes are functionally checked
for GAP-MS/PepLocus compatibility; installed packages are not replaced by the
pipeline. A compatible newer stable release can be installed in the active native
environment or built into an updated image.

## Results and interpretation

Start with `OUTDIR/gapms/results/report.html`. Its directory contains mapping
tracks, scores, supported models, review candidates and diagnostics.
`OUTDIR/gapms/versions.yml` records actual GAP-MS/PepLocus/Python versions and source
fingerprints. `OUTDIR/pipeline_info/` contains parameter/runtime provenance,
Nextflow trace, timeline and execution report.

All exact mappings are retained. Default analysis uses trypsin-compatible
placements; `--non_tryptic true` selects all exact placements as evidence.
Peptide compatibility does not validate every gene-model boundary. GAP-MS's
classifier/structural-warning and diagnostic q-value-label limitations remain;
treat supported models and annotation proposals as evidence for review. See
[validation](validation.md) for verified behavior and remaining limitations.

## Peptide metadata

Recognized sequence headers include `sequence`, `Peptide Sequence`, FragPipe and
Casanovo-compatible names. Tables can have different column order. Duplicate
identifications and original modification strings are retained. The preparer
normalizes only the sequence selected for mapping, and carries through quality
columns plus source file/row information. Conflicting sequence columns, malformed
tables, nonfinite q-values and q-values outside [0,1] fail explicitly.

Known decoy protein accessions beginning with `--decoy_tag` (default `rev_`) and
rows flagged by common `decoy`/`is_decoy` fields are excluded. The preparer cannot
infer contamination or identification confidence from sequence-only lists.
An identification passing in one source remains passing under GAP-MS's existing
minimum-q-value policy; merging separately filtered files does not estimate a new
pooled FDR. Missing q-values remain unknown. No spectrum validation is performed.

## Optional gene prediction

Supplied annotations are used directly; predictors are never run by default.

```bash
nextflow run main.nf --genome_fasta genome.fa --peptides peptides.tsv \
  --genome_option helixer --lineage_helixer land_plant --species Daucus_carota \
  --outdir helixer-results

nextflow run main.nf --genome_fasta genome.fa --peptides peptides.tsv \
  --genome_option tiberius --model_cfg_tiberius angiosperms \
  --outdir tiberius-results
```

Choose a lineage/model appropriate for the organism. Native tools must be on
PATH (`Helixer.py`, `tiberius.py`, configurable with `--tiberius_executable`).
The model configuration may be a built-in model name or an existing YAML file;
custom configuration files are staged into the task for native/container execution.
Any additional files referenced inside that YAML must also be accessible to Tiberius. Models may be downloaded by
the upstream tool into task-local writable caches. GPU execution is optional and
requires suitable hardware, drivers and scheduler requests. The current wrappers
are contract-tested; real inference is hardware/model dependent.

## Casanovo

```bash
nextflow run main.nf --genome_fasta genome.fa --annotations genes.gtf \
  --peptide_identification casanovo --raw_ms_files '/data/*.{raw,mzML,mgf}' \
  --peptide_score 0.8 --outdir casanovo-results
```

Thermo RAW files are converted to mzML with ThermoRawFileParser; mzML/MGF go directly
to Casanovo. Each spectrum file is an independent task; mzTab PSMs are merged by
column name after filtering `search_engine_score[1]`. The default threshold 0.8
is a model score threshold, not FDR. `--mzTab_casanovo '/data/*.mztab'` skips actual
inference and uses existing mzTab files. RAW conversion/inference need their tools
or containers; no GPU is enabled implicitly.

## FragPipe

```bash
nextflow run main.nf --genome_fasta genome.fa --annotations genes.gtf \
  --peptide_identification fragpipe --raw_ms_files '/data/*.mzML' \
  --config_tools_folder /data/licensed-tools \
  --fragpipe_workflow /data/search.workflow --outdir fragpipe-results
```

Supply already obtained, licensed FragPipe components (MSFragger/IonQuant/diaTracer
as required by the selected workflow). There is no interactive email/license
acceptance or download during workflow execution. The directory is copied into
task scratch, avoiding host-only mounts and changes to the repository.

Use `--fasta_file proteins.faa` for a supplied search database; otherwise the GAP-MS annotation parser
extracts proteins with source-aware IDs and the same phase/stop conventions used
for downstream assessment. Content-aware gzip support is retained here too.
Philosopher adds decoys and optional contaminants; `--add_contaminants false`
disables adding contaminants. Each staged spectrum gets a manifest row in one
experiment with a distinct numeric replicate. Supply a scientifically appropriate
FragPipe workflow; complex biological experimental designs require separate runs
or a future explicit manifest interface. The workflow's database path and decoy tag are replaced
in a task-local copy, keeping decoy generation, search and peptide exclusion consistent. Actual resource limits come from Nextflow.

FragPipe 23.1 is the configured container version; override `--fragpipe_container`
and `--fragpipe_executable` for a different verified installation. The public SIF
used for core GAP-MS is not a FragPipe image. Real FragPipe execution needs its
licensed tools and suitable spectra; command-contract tests do not test MS search.

## pyVARUS

`--taxID ID` selects a species-level NCBI taxon and runs pyVARUS to obtain a BAM;
it is mutually exclusive with `--rna_seq_bam`. This requires network access,
`varus` and its alignment/SRA dependencies or the configured pyVARUS container.
`--varus_max_batches` (default 1000) bounds the sampling run. The wrapper requests
`--keep-bam`; GAP-MS subsequently performs its own RNA reconstruction. The
obsolete TransDecoder/VARUS local SIF files are no longer required.

The NCBI/SRA and actual pyVARUS branch is not part of offline smoke tests. For
reproducible production work, prepare and archive the sorted BAM and provide it
with `--rna_seq_bam` instead.

## Migration from the original pipeline

- Default execution is local, with no scheduler/GPU/container selected.
- `--peptides` bypasses MS search and no longer requires `--raw_ms_files`.
- The old `--peptide_identification PATH` spelling remains a file/glob alias.
- Prediction is explicit (`--genome_option none|helixer|tiberius`), default `none`.
- `--prediction_gff_file` / `--ref_gtf` are annotations passed with current GAP-MS
  `-g` options; multiple supplied annotations enable consensus.
- Removed obsolete GAP-MS flags `-f/-rg/-rf/-m/-s` and pipeline parameters
  `mapping/scores/iterative/ref_fasta/output`. Unknown flags fail instead of
  being silently ignored. Protein FASTA remains a FragPipe search input only.
- Outputs go under `--outdir`; no files are published to the source repository.
- Unused MultiQC example code and old architecture-specific placeholder profiles
  were removed. The current nf-core template supplies validation and execution
  infrastructure; GAP-MS supplies the scientific HTML report.
- Conda/Mamba profiles now declare core dependencies explicitly. Optional upstream
  tools require a native installation or a supported container profile.

## Full biological validation

The `test` profile is an offline synthetic smoke test. The `test_full` profile
accepts an archived biological dataset via `-params-file`. For the carrot dataset
used in validation, provide `fasta`, `peptides`, `gtf` and `outdir` paths in that
file. A public biological full-test fixture and its license/accessions must be
agreed with nf-core before community submission; no unrelated template dataset is
used as a substitute. See [submission requirements](nfcore_submission.md).

Conda and Mamba profiles install the core supplied-peptide workflow and BAM
reconstruction dependencies. Optional prediction, MS identification and pyVARUS
branches require a container profile or a native installation and are rejected
early with Conda profiles. Licensed tools, GPU drivers, model weights and external
databases still require the setup described for each optional branch.

Before a clean Conda/Mamba run, export `PYTHONNOUSERSITE=1` so pip cannot treat
packages from `~/.local` as installed environment dependencies. Use a current
Conda/libmamba or Micromamba solver; older classic solvers can be slow. With
Micromamba, add `conda.useMicromamba = true` in a site configuration and use
`-profile conda -c site.config`.
