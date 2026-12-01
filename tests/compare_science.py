#!/usr/bin/env python3
"""Compare deterministic scientific outputs, excluding runtime/path provenance."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('expected',type=Path);p.add_argument('actual',type=Path)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    report={'expected':str(a.expected),'actual':str(a.actual),'files':{},'summaries':{}}
    for key in ['mapping','assessment']:
        expected=json.loads((a.expected/'diagnostics/reports/summary.json').read_text())[key]
        actual=json.loads((a.actual/'diagnostics/reports/summary.json').read_text())[key]
        report['summaries'][key]={'equal':expected==actual,'expected':expected,'actual':actual}
    for name in ['peptides.bed','peptides.tryptic.bed','all_proteins_scores.tsv','supported_genes.gtf','diagnostics/mapping/mapped_peptides.tsv']:
        left=a.expected/name;right=a.actual/name
        if not left.exists() and not right.exists():continue
        lh=digest(left) if left.exists() else None;rh=digest(right) if right.exists() else None
        report['files'][name]={'equal':lh==rh,'expected_sha256':lh,'actual_sha256':rh}
    report['passed']=all(r['equal'] for r in report['summaries'].values()) and all(r['equal'] for r in report['files'].values())
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
