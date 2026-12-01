# GAP-MS Nextflow

[![Nextflow](https://img.shields.io/badge/version-%E2%89%A526.04.6-green?style=flat&logo=nextflow&logoColor=white&color=%230DC09D&link=https%3A%2F%2Fnextflow.io)](https://www.nextflow.io/)
[![nf-core template version](https://img.shields.io/badge/nf--core_template-4.2.2-green?style=flat&logo=nfcore&logoColor=white&color=%2324B064&link=https%3A%2F%2Fnf-co.re)](https://github.com/nf-core/tools/releases/tag/4.2.2)

Map mass spectrometry peptides to a genome and assess gene annotations with
[GAP-MS](https://github.com/qussai96/GAP-MS). Start from existing peptide tables,
or identify peptides with Casanovo or FragPipe. Supply gene annotations, generate
them with Helixer/Tiberius, and optionally add RNA-seq evidence.

Uses the nf-core template (tools 4.2.2). This external project is being prepared
for community review and is not an accepted nf-core pipeline.

## Choose your workflow

| Starting data / goal                         | Options                                                                 |
| -------------------------------------------- | ----------------------------------------------------------------------- |
| Peptides and genome: map peptide locations   | `--input samplesheet.csv --fasta genome.fa`                             |
| Assess an existing annotation                | Add `--gtf genes.gtf` (GTF or GFF3)                                     |
| Compare and combine annotation evidence      | Supply multiple files with `--annotations`                              |
| Add aligned RNA-seq evidence                 | Add `--rna_seq_bam aligned.bam`                                         |
| Predict genes with Helixer                   | Add `--genome_option helixer --lineage_helixer land_plant`              |
| Predict genes with Tiberius                  | Add `--genome_option tiberius --model_cfg_tiberius angiosperms`         |
| Identify peptides from spectra with Casanovo | Use `--peptide_identification casanovo --raw_ms_files 'spectra/*.mzML'` |
| Search spectra with FragPipe                 | Use `--peptide_identification fragpipe` and the search inputs below     |
| Obtain RNA evidence with pyVARUS             | Add `--taxID ID` instead of supplying a BAM                             |

## Setup and first test

Requires Bash, Java 17+ (21 recommended) and Nextflow **26.04.6 or newer**.
Native execution also requires Python 3.10+ and a compatible GAP-MS installation.
The following installs the tested GAP-MS source, including the gzip-reporting fix:

```bash
git clone https://github.com/qussai96/GAP-MS-nextflow.git
cd GAP-MS-nextflow
conda create -n gapms-nextflow -c conda-forge -c bioconda \
  python=3.10 pip openjdk=21 'nextflow>=26.04.6' stringtie transdecoder=5.5.0 samtools
conda activate gapms-nextflow
export PYTHONNOUSERSITE=1
python -m pip install https://github.com/qussai96/GAP-MS/archive/3f4e8f0.tar.gz
nextflow run main.nf -profile test --outdir smoke-results
```

The first run downloads the pinned nf-schema plugin. For containers or automatic
Conda dependency installation, see [execution profiles](#execution-profiles).

## Supply peptides and annotations

Create a CSV with a unique sample/run ID and an absolute peptide-file path per row:

```csv
sample,peptides
run1,/data/run1.peptides.tsv
run2,/data/run2.peptides.tsv
```

```bash
# Assess an annotation using the pooled peptide evidence
nextflow run main.nf --input samplesheet.csv --fasta genome.fa \
  --gtf genes.gtf --outdir assessment

# Map peptides without an annotation
nextflow run main.nf --input samplesheet.csv --fasta genome.fa \
  --outdir mapping

# Supply one peptide file directly instead of a samplesheet
nextflow run main.nf --peptides peptides.tsv --fasta genome.fa \
  --gtf genes.gtf --outdir single-run
```

Peptide inputs support TSV, CSV, plain sequence lists and peptide FASTA. FragPipe
peptide tables are supported; use `--peptide_column COLUMN` for a custom sequence
header. Samplesheet files are pooled against **one common assembly**, retaining
sample IDs and source metadata. Pooling does not estimate a new combined FDR.

### Multiple annotations and RNA evidence

Use a JSON parameter file for lists, for example `analysis.json`:

```json
{
  "fasta": "/data/genome.fa",
  "peptides": ["/data/run1.tsv", "/data/run2.tsv"],
  "annotations": ["/data/helixer.gff3", "/data/braker.gtf"],
  "outdir": "consensus"
}
```

```bash
# Multiple annotation sources enable the GAP-MS consensus workflow
nextflow run main.nf -params-file analysis.json

# Add RNA reconstruction from a coordinate-sorted BAM
nextflow run main.nf --input samplesheet.csv --fasta genome.fa \
  --gtf genes.gtf --rna_seq_bam aligned.bam --outdir with-rna
```

The BAM must use the assembly's contig names. Adjacent BAI/CSI indexes are detected;
use `--bam_index FILE` for an explicitly named index. Native RNA reconstruction
requires StringTie and TransDecoder. `--taxID ID` runs pyVARUS to obtain RNA evidence
instead; this needs network access and its upstream dependencies.

## Generate annotations

Choose an appropriate lineage or model for your organism. These examples use
installed native tools; container profiles are also available.

```bash
nextflow run main.nf --input samplesheet.csv --fasta genome.fa \
  --genome_option helixer --lineage_helixer land_plant --species Daucus_carota \
  --outdir helixer-results

nextflow run main.nf --input samplesheet.csv --fasta genome.fa \
  --genome_option tiberius --model_cfg_tiberius angiosperms \
  --outdir tiberius-results
```

A supplied `--gtf` or `--annotations` can accompany a prediction. Tiberius also
accepts an existing model YAML through `--model_cfg_tiberius`. Models, tool
installations and GPU resources must be available for the selected predictor.

## Identify peptides from spectra

### Casanovo

```bash
nextflow run main.nf --fasta genome.fa --gtf genes.gtf \
  --peptide_identification casanovo --raw_ms_files '/data/*.mzML' \
  --peptide_score 0.8 --outdir casanovo-results

# Reuse existing Casanovo mzTab files, skipping inference
nextflow run main.nf --fasta genome.fa --gtf genes.gtf \
  --peptide_identification casanovo --mzTab_casanovo '/data/*.mztab' \
  --outdir mztab-results
```

Casanovo accepts mzML/MGF spectra; Thermo RAW input is converted with
ThermoRawFileParser. `--peptide_score` filters Casanovo scores and is **not an FDR
threshold**. Do not supply `--input` or `--peptides` with an identification tool.

### FragPipe

```bash
nextflow run main.nf --fasta genome.fa --gtf genes.gtf \
  --peptide_identification fragpipe --raw_ms_files '/data/*.mzML' \
  --config_tools_folder /data/licensed-tools \
  --fragpipe_workflow /data/search.workflow --outdir fragpipe-results
```

Supply the licensed search components required by your workflow. Add
`--fasta_file proteins.faa` to use a search database; otherwise proteins are
extracted from the annotations. Decoys and contaminants are prepared with
Philosopher. See [FragPipe setup](docs/usage.md#fragpipe) for details.

## Main analysis options

| Parameter              | Default      | Purpose                                                                                                                                |
| ---------------------- | ------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| `--non_tryptic`        | `false`      | Use all exact peptide placements as analysis evidence instead of only trypsin-compatible placements. Both mapping tracks are retained. |
| `--min_length`         | `6`          | Minimum peptide sequence length.                                                                                                       |
| `--max_peptide_qvalue` | `0.01`       | Threshold for available identification q-values; missing values remain unknown.                                                        |
| `--peptide_column`     | Auto-detect  | Sequence column in supplied peptide tables.                                                                                            |
| `--genetic_code`       | `1`          | NCBI translation table; RNA/consensus modes require table 1.                                                                           |
| `--rna_library`        | `unstranded` | RNA library type: `unstranded`, `firststrand` or `secondstrand`.                                                                       |
| `--rescue_one_edit`    | `false`      | Run separate exploratory one-edit peptide rescue.                                                                                      |
| `--keep_work`          | `false`      | Retain GAP-MS internal search intermediates.                                                                                           |
| `--threads`            | `8`          | Requested core analysis CPUs, bounded by configured resource limits.                                                                   |
| `--outdir`             | `results`    | Directory for published results.                                                                                                       |

For example, select all exact placements and a higher minimum peptide length:

```bash
nextflow run main.nf --input samplesheet.csv --fasta genome.fa \
  --gtf genes.gtf --non_tryptic true --min_length 8 --outdir all-placements
```

Show parameter help with `nextflow run main.nf --help` or `--help_full`.
The [full usage guide](docs/usage.md) covers aliases, search settings and overrides.

## Execution profiles

| Profile                     | Use                                                                                                                 |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Default / `native`          | Local execution with tools installed on `PATH`.                                                                     |
| `conda` / `mamba`           | Install core supplied-peptide and BAM reconstruction dependencies. Export `PYTHONNOUSERSITE=1` before provisioning. |
| `docker`                    | Run tools in Docker containers.                                                                                     |
| `apptainer` / `singularity` | Run tools in containers, including on HPC systems.                                                                  |
| `slurm`                     | Submit tasks to SLURM; configure your site's queue/account.                                                         |
| `gpu`                       | Enable container GPU passthrough; scheduler GPU allocation is configured separately.                                |
| `test`                      | Run the bundled synthetic smoke dataset.                                                                            |

Combine profiles, for example `-profile apptainer,slurm,gpu`. Optional prediction,
MS identification and pyVARUS branches require native tools or containers rather
than the Conda profiles.

The configured core GHCR image still needs public publication. Until then, build
an image from this repository and provide it explicitly:

```bash
docker build -f containers/Dockerfile -t gapms-nextflow:1.4.1-3f4e8f0 .
nextflow run main.nf -profile test,docker \
  --gapms_container gapms-nextflow:1.4.1-3f4e8f0 --outdir smoke-docker
```

See [container instructions](docs/usage.md#profiles-and-containers) for Apptainer,
Micromamba and image overrides for optional tools.

### Resources and resume

Default resource limits are **8 CPUs, 24 GB RAM and 24 hours per task**. Set limits
in a site configuration, for example `resources.config`:

```groovy
process.resourceLimits = [cpus: 4, memory: '16 GB', time: '12h']
```

```bash
nextflow run main.nf -c resources.config --input samplesheet.csv \
  --fasta genome.fa --gtf genes.gtf --outdir results
# Resume the same command with unchanged inputs and parameters
nextflow run main.nf -c resources.config --input samplesheet.csv \
  --fasta genome.fa --gtf genes.gtf --outdir results -resume
```

Use a new output directory when inputs, analysis parameters or core software
change. Nextflow options use one dash (`-profile`, `-resume`, `-params-file`);
pipeline parameters use two (`--fasta`, `--outdir`).

## Results and documentation

Open **`OUTDIR/gapms/results/report.html`**. The same directory contains peptide
mapping tracks, annotation scores, supported models and diagnostics. Execution
reports, parameter records and software provenance are in `OUTDIR/pipeline_info/`.

- [Output guide](docs/output.md)
- [Detailed usage and optional tool setup](docs/usage.md)
- [Validation results](docs/validation.md)
- [Contributing and tests](docs/CONTRIBUTING.md)
- [nf-core submission checklist](docs/nfcore_submission.md) · [Citations](CITATIONS.md)

## Credits

This pipeline was developed by Sonia Błaszczak and
[Qussai Abbas](https://scholar.google.com/citations?user=KLm0AFcAAAAJ&hl=en)
in the research group of
[Prof. Dr. rer. nat. Dimitrij Frischmann](https://www.professoren.tum.de/en/frischman-dimitrij/).

Template and utilities: Ewels et al. (2020), [doi:10.1038/s41587-020-0439-x](https://doi.org/10.1038/s41587-020-0439-x).
