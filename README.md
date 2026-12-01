# GAP-MS Nextflow

[![Nextflow](https://img.shields.io/badge/version-%E2%89%A526.04.6-green?style=flat&logo=nextflow&logoColor=white&color=%230DC09D&link=https%3A%2F%2Fnextflow.io)](https://www.nextflow.io/)
[![nf-core template version](https://img.shields.io/badge/nf--core_template-4.2.2-green?style=flat&logo=nfcore&logoColor=white&color=%2324B064&link=https%3A%2F%2Fnf-co.re)](https://github.com/nf-core/tools/releases/tag/4.2.2)

Map mass spectrometry peptides to a genome and assess gene annotations with
[GAP-MS](https://github.com/qussai96/GAP-MS). Runs locally by default; annotations
and RNA-seq evidence are optional.

Uses the [nf-core template](https://nf-co.re) (tools 4.2.2); this external project
is being prepared for community review and is not an accepted nf-core pipeline.

## Setup

Requires Bash, Java 17+ (21 recommended), Nextflow 26.04+, and Python 3.10+ with
GAP-MS 1.4.1 including the gzip-reporting fix, or a compatible newer release.
To install the tested version in a separate environment:

```bash
conda create -n gapms-nextflow -c conda-forge -c bioconda \
  python=3.10 pip openjdk=21 'nextflow>=26.04' stringtie transdecoder=5.5.0 samtools
conda activate gapms-nextflow
python -m pip install https://github.com/qussai96/GAP-MS/archive/3f4e8f0.tar.gz
```

## Run

From this repository, first run the small bundled test:

```bash
nextflow run main.nf -profile test --outdir smoke-results
```

Create `samplesheet.csv` with one peptide identification file per row:

```csv
sample,peptides
run1,/data/peptides.tsv
```

```bash
nextflow run main.nf --input samplesheet.csv --fasta genome.fa \
  --gtf genes.gtf --outdir results
```

Files are pooled against one common assembly. Omit `--gtf` for mapping only;
add `--rna_seq_bam aligned.bam` for RNA evidence. Analysis uses tryptic placements
by default; `--non_tryptic true` selects all exact placements.

Defaults request **8 CPUs and 24 GB RAM**. Set task resources through `process.resourceLimits` in a site config (`-c`);
see the usage guide. Add `-resume` to continue an unchanged run; use a
new output directory when inputs, parameters or core software change.

## Results and more options

Open **`results/gapms/results/report.html`**. Mapping tracks, scores, supported
models and diagnostics are beside it; execution records are in `results/pipeline_info/`.

- [Output guide](docs/output.md) · [nf-core submission checklist](docs/nfcore_submission.md).
- [Full usage](docs/usage.md): multiple inputs, containers, SLURM and optional tools.
- [Validation](docs/validation.md): tests, carrot comparison and limitations.
- [Contributing and tests](docs/CONTRIBUTING.md) · [Citations](CITATIONS.md).

This pipeline was developed by Sonia Błaszczak under the supervision of
[Qussai Abbas](https://scholar.google.com/citations?user=KLm0AFcAAAAJ&hl=en)
in the research group of
[Prof. Dr. rer. nat. Dimitrij Frischmann](https://www.professoren.tum.de/en/frischman-dimitrij/).

Template and utilities: Ewels et al. (2020), [doi:10.1038/s41587-020-0439-x](https://doi.org/10.1038/s41587-020-0439-x).
