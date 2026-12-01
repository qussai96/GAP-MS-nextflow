#!/usr/bin/env python3
"""Use the same interpreter for version checks, peptide helpers and GAP-MS itself."""
import argparse
import importlib.metadata
import sys
from check_gapms import check


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--versions', required=True)
    p.add_argument('args', nargs=argparse.REMAINDER)
    args = p.parse_args()
    try:
        check(args.versions)
        from gapms_v1.cli import main as gapms_main
        return gapms_main(args.args[1:] if args.args[:1] == ['--'] else args.args)
    except (ImportError, importlib.metadata.PackageNotFoundError, ValueError) as error:
        p.exit(1, f'{error}\n')


if __name__ == '__main__': sys.exit(main())
