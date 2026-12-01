# Preparing an nf-core submission

This is an external pipeline using nf-core/tools 4.2.2. Passing technical checks
is necessary, but it does not establish community acceptance or permission to
use the `nf-core/` namespace.

## Technical preparation

- Use the official template and retain `.nf-core.yml`, `modules.json`, the vanilla
  `TEMPLATE` branch and template-derived CI.
- Develop on `dev`, with release code on `master`. The local branches have been
  prepared; the scheduled template-sync workflow opens update pull requests.
  Enable GitHub Actions permission to create pull requests; repository settings and branch protection must be configured on GitHub.
- Run `nf-core pipelines lint`, `prek run --all-files`, `nf-test test`, and the real
  regression suite documented in [validation](validation.md).
- Use versioned containers or immutable digests. The core Docker publication
  workflow builds and tests the source image before publishing its fixed tag.
- Keep the README short; maintain full usage, output, testing, license and citation
  documentation. Optional tools require their own dependencies and live validation.

Run template lint from the repository root, as CI does. No nf-core functional
checks are disabled to hide failing analysis behavior. The generated external-
template exceptions cover branding and deliberately unused example tools.

## Required publication and community steps

1. Discuss the proposed scope and name with nf-core, including overlap with
   existing proteomics/proteogenomics workflows. Submit a public proposal and agree
   a maintainer team. A [proposal draft](nfcore_proposal.md) is provided.
2. Push the prepared code and `TEMPLATE` branch. Run **Publish GAP-MS container**,
   make the resulting GHCR package public, and verify an unauthenticated pull and
   the container CI results. Publication has not been performed by this migration.
3. Agree a redistributable biological full-test dataset, document its accessions,
   license, expected results and checksums, and contribute it to
   `nf-core/test-datasets`. The bundled synthetic fixtures are MIT-licensed smoke
   tests; they are not represented as a public biological full-test dataset.
   The nine-crop mass-spectrometry source is ProteomeXchange/PRIDE
   **PXD076526**, confirmed by the submitter as awaiting release. It cannot yet
   supply anonymous public CI downloads. Record the released file checksums and
   dataset-specific reuse terms before distributing a derived test subset.
4. Configure `conf/test_full.config` with the agreed public data. Until then, it
   accepts an archived real dataset through `-params-file`; the local carrot
   validation is documented separately and is not assumed to be hosted publicly.
5. Request community review and repository transfer when invited. After adoption,
   regenerate template metadata with the approved `nf-core` organization/name,
   enable the corresponding branding and organization workflows, and configure
   repository topics, branch protection, required checks and shared test runners.
6. Before the first release, use a stable semantic version, run release lint and
   the full tests, register the release DOI/Zenodo record, update citations and
   request the nf-core release review. The development version is not a release.

Do not label the pipeline accepted or fully submission-ready while any required
publication, data, review or execution gate remains open. See the current
[contribution process](https://nf-co.re/docs/contributing/contribute-new-pipelines)
and [pipeline specifications](https://nf-co.re/docs/specifications/pipelines/overview).
