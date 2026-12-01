# Citations

Cite only the tools and methods used in a particular run; optional branches are not
executed by default. Exact core runtime versions are recorded in the results.

- **GAP-MS:** [project and manuscript](https://github.com/qussai96/GAP-MS).
- **PepLocus:** the peptide mapping dependency of GAP-MS; use its installed release's citation guidance.
- **Nextflow:** Di Tommaso et al. (2017), [doi:10.1038/nbt.3820](https://doi.org/10.1038/nbt.3820).
- **Helixer**, if selected: [upstream project and citation](https://github.com/usadellab/Helixer).
- **Tiberius**, if selected: [upstream project and citation](https://github.com/Gaius-Augustus/Tiberius).
- **Casanovo**, if selected: [upstream documentation](https://casanovo.readthedocs.io/).
- **FragPipe**, if selected: [citation guidance](https://fragpipe.nesvilab.org/).
  Its licensed components and workflow-specific tools may require additional citations.
- **ThermoRawFileParser**, if vendor RAW conversion is selected:
  [upstream project](https://github.com/compomics/ThermoRawFileParser).
- **pyVARUS**, if selected: [upstream project](https://github.com/Gaius-Augustus/pyVARUS).
  Retain its generated citation and replay provenance files.
- **StringTie / TransDecoder**, if BAM mode is selected: follow the installed versions'
  citation guidance as described by [GAP-MS](https://github.com/qussai96/GAP-MS).

The pipeline's contract stand-ins are tests, not scientific methods or replacement tools.

This pipeline reuses the nf-core template and utility subworkflows under the MIT license.
Cite Ewels et al. (2020), **The nf-core framework for community-curated bioinformatics pipelines**,
[doi:10.1038/s41587-020-0439-x](https://doi.org/10.1038/s41587-020-0439-x).
