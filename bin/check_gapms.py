#!/usr/bin/env python3
"""Validate the actual Python runtime used for GAP-MS and record its provenance."""
import argparse
import gzip
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace


def check(output):
    import gapms_v1
    import peplocus
    from gapms_v1.outputs import legacy_scores
    version = importlib.metadata.version('gapms')
    match = re.fullmatch(r'(\d+)\.(\d+)\.(\d+)(?:\+[^\s]+)?', version)
    if not match or tuple(map(int, match.groups())) < (1, 4, 1):
        raise ValueError(f'GAP-MS >=1.4.1 (stable release) required, found {version}')
    # Functional check: original 1.4.1 shipped before the gzip reporting fix.
    with tempfile.TemporaryDirectory(prefix='gapms-check-') as tmp:
        root = Path(tmp)
        annotation = root/'annotation.gtf'
        annotation.write_bytes(gzip.compress(b'# gzip reporting compatibility probe\n'))
        try:
            legacy_scores(root, root/'diagnostics', SimpleNamespace(gtf=[annotation]))
        except (UnicodeDecodeError, gzip.BadGzipFile) as error:
            raise ValueError('GAP-MS lacks the gzip reporting fix. Install commit 3f4e8f0 or a newer release.') from error
    if version == '1.4.1' and peplocus.__version__ != '0.7.0':
        raise ValueError(f'GAP-MS 1.4.1 requires PepLocus 0.7.0, found {peplocus.__version__}')
    digest = hashlib.sha256()
    for path in sorted(Path(gapms_v1.__file__).parent.rglob('*.py')):
        digest.update(str(path.relative_to(Path(gapms_v1.__file__).parent)).encode())
        digest.update(path.read_bytes())
    peplocus_digest = hashlib.sha256()
    for path in sorted(Path(peplocus.__file__).parent.rglob('*.py')):
        peplocus_digest.update(str(path.relative_to(Path(peplocus.__file__).parent)).encode())
        peplocus_digest.update(path.read_bytes())
    dependencies = {}
    for distribution in ['gapms', 'peplocus']:
        for requirement in importlib.metadata.requires(distribution) or []:
            name = re.match(r'[A-Za-z0-9_.-]+', requirement).group(0)
            if 'extra ==' in requirement:
                continue
            try:
                dependencies[name.lower()] = importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError:
                dependencies[name.lower()] = 'not_installed'
    versions = {'GAPMS': {'gapms': gapms_v1.__version__, 'peplocus': peplocus.__version__,
                          'python': sys.version.split()[0], 'dependencies': dict(sorted(dependencies.items())), 'implementation_sha256': digest.hexdigest(), 'peplocus_implementation_sha256': peplocus_digest.hexdigest()}}
    Path(output).write_text(json.dumps(versions, indent=2)+'\n')
    print(f'GAP-MS {version}; PepLocus {peplocus.__version__}', flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', required=True)
    args = p.parse_args()
    try:
        check(args.output)
    except (ImportError, importlib.metadata.PackageNotFoundError, ValueError) as error:
        p.exit(1, f'{error}\nActivate an environment with the current GAP-MS or select an updated container.\n')


if __name__ == '__main__': main()
