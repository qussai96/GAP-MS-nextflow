# Changelog

## 1.1.0dev

- Replace obsolete GAP-MS CLI integration with current mapping, annotation,
  consensus and BAM inputs, preserving identification metadata.
- Default to native/local execution; opt-in containers, scheduler and GPU profiles.
- Replace unrelated template schemas/tests with real pipeline validation and fixtures.
- Correct optional prediction, mzTab/Casanovo, RAW conversion and FragPipe wiring.
- Remove interactive licensed-tool downloads and repository-directory publication.
- Check the actual GAP-MS runtime, gzip reporting compatibility and source fingerprint;
  use fingerprints in resume cache keys and refuse stale output reuse.
- Add portable source/container recipes, execution provenance and migration guidance.
