# Contributing

Keep supplied-peptide native execution free of scheduler and GPU requirements.
Use the pinned nf-schema plugin and maintained nf-core utilities. Declare every
parameter in `nextflow_schema.json` and `nextflow.config`. Optional tools belong in
separate processes that produce the same core GAP-MS inputs.

Run helper tests, then the real integration suite with Java, Nextflow and GAP-MS
available in the active environment:

```bash
python -m unittest discover -s tests -p test_helpers.py -v
GAPMS_RUN_INTEGRATION=1 python -m unittest discover -s tests -v
```

See [validation](validation.md) for runtime versions and retained test evidence. Distinguish
real tool execution from `tests/contracts/tool.py` stand-ins. Add a regression test
that reproduces a bug before fixing it. Changes to tool versions or command-line
interfaces require corresponding contract tests and, where possible, real tool tests.

Never commit work directories, input datasets, licensed components, model weights,
container images or generated analysis outputs. `-resume` must reuse unchanged
scientific tasks, while runtime changes must invalidate their cache fingerprints.

Use nf-core/tools 4.2.2 and nf-test 0.9.4 for template checks:

```bash
nf-core pipelines lint --dir .
prek run --all-files
nf-test test
```

Develop on `dev`, preserve the vanilla `TEMPLATE` branch and synchronize with the
upstream template. Before a stable release, update the version consistently and
run `nf-core pipelines lint --release`. Functional tests and container publication
must pass; do not suppress failing lint checks to claim submission readiness.
