#!/usr/bin/env python3
"""Read mzTab PSM records by header name, preserving scores (not inventing q-values)."""
import argparse
import csv
import math
from pathlib import Path
from prepare_peptides import open_text


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--min-score', type=float, default=0.8)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('inputs', nargs='+', type=Path)
    a = p.parse_args()
    rows = []
    try:
        for path in a.inputs:
            header = None
            with open_text(path) as f:
                for number, line in enumerate(f, 1):
                    cols = line.rstrip('\r\n').split('\t')
                    if cols[0] == 'PSH':
                        header = cols[1:]
                        if not {'sequence','search_engine_score[1]'} <= set(header):
                            raise ValueError(f'{path}: missing sequence/search_engine_score[1]')
                    elif cols[0] == 'PSM':
                        if header is None or len(cols)-1 != len(header):
                            raise ValueError(f'{path}:{number}: malformed PSM record')
                        r = dict(zip(header, cols[1:]))
                        if r['search_engine_score[1]'] in {'null','NA',''}: continue
                        score = float(r['search_engine_score[1]'])
                        if not math.isfinite(score): raise ValueError(f'{path}:{number}: nonfinite peptide score')
                        if score >= a.min_score:
                            r['pipeline_source_file'] = str(path)
                            rows.append(r)
            if header is None: raise ValueError(f'{path}: missing PSH header')
        if not rows: raise ValueError('No mzTab peptides pass --peptide_score')
        fields = ['sequence'] + sorted(set().union(*(r.keys() for r in rows)) - {'sequence'})
        with a.output.open('w', newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
    except (ValueError,OSError) as e:
        p.exit(1,f'{e}\n')


if __name__ == '__main__': main()
