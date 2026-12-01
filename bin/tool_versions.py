#!/usr/bin/env python3
"""Record actual local-tool versions; unsupported probes are explicitly unreported."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--process', required=True)
    p.add_argument('--tool', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    if args.tool == 'python3':
        version = sys.version.split()[0]
    else:
        distributions = {'Helixer.py': 'Helixer', 'tiberius.py': 'tiberius'}
        try:
            version = importlib.metadata.version(distributions.get(args.tool, args.tool))
        except importlib.metadata.PackageNotFoundError:
            try:
                result = subprocess.run([args.tool, '--version'], capture_output=True, text=True, timeout=30)
                lines = (result.stdout + result.stderr).strip().splitlines()
                version = lines[0].strip() if result.returncode == 0 and lines else 'unreported'
            except (OSError, subprocess.TimeoutExpired):
                version = 'unreported'
    Path(args.output).write_text(json.dumps({args.process: {args.tool: version}}, indent=2) + '\n')
    if version == 'unreported':
        print(f'WARNING: {args.tool} does not expose a supported version probe; retain its image digest.', file=sys.stderr)


if __name__ == '__main__':
    main()
