# Output

For an output directory of `results`, open
`results/gapms/results/report.html`. Preserve the entire result directory so its
linked tables, tracks and diagnostics remain available.

| Path within the output directory                | Contents                                                                    |
| ----------------------------------------------- | --------------------------------------------------------------------------- |
| `gapms/results/report.html`                     | Scientific overview and review links                                        |
| `gapms/results/peptides.bed`                    | All exact peptide mapping placements                                        |
| `gapms/results/peptides.tryptic.bed`            | Trypsin-compatible placements                                               |
| `gapms/results/all_proteins_scores.tsv`         | Annotation scores when annotations are supplied                             |
| `gapms/results/supported_genes.gtf`             | Peptide-supported models for review                                         |
| `gapms/results/diagnostics/`                    | Identification records, mapping evidence, assessment and run manifest       |
| `gapms/versions.yml`                            | Actual GAP-MS, PepLocus and Python versions and implementation fingerprints |
| `pipeline_info/gapms_software_versions.yml`     | Software versions collected from executed modules                           |
| `pipeline_info/parameters.json`                 | Parameters and input SHA-256 identities used for safe resume                |
| `pipeline_info/software.json`                   | Core runtime fingerprint                                                    |
| `pipeline_info/execution_*`                     | Nextflow trace, timeline and execution report                               |
| `pipeline_info/pipeline_dag_*`                  | Workflow DAG                                                                |
| `prediction/`, `casanovo/`, `fragpipe/`, `rna/` | Results of explicitly enabled upstream branches                             |

Mapping-only runs omit annotation-specific outputs. Non-tryptic mode changes which
placements are used as analysis evidence; it does not discard the complete mapping
track. Known decoys are filtered before mapping; identification q-values and
source file/row metadata are retained.

Classifier scores are not calibrated probabilities. Peptide support cannot
validate an entire gene structure. Review structural warnings, internal stops,
ambiguous loci and missing identification quality before interpreting supported
models as biological predictions. See [validation](validation.md).
