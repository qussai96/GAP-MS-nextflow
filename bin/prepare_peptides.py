#!/usr/bin/env python3
"""Merge peptide sources without discarding identification/confidence columns."""
import argparse
import csv
import gzip
import math
from pathlib import Path
from peplocus.io import HEADERS, normalize_peptide, read_peptides


def open_text(path):
    with open(path, 'rb') as f:
        compressed = f.read(2) == b'\x1f\x8b'
    return gzip.open(path, 'rt', encoding='utf-8-sig', newline='') if compressed else open(path, encoding='utf-8-sig', newline='')


def records(path, column=None, decoy_prefix="rev_"):
    with open_text(path) as f:
        lines = [line for line in f if line.strip() and not line.lstrip().startswith('#')]
    if not lines:
        raise ValueError(f'Empty peptide input: {path}')
    first = lines[0].strip()
    delimiter = '\t' if '\t' in first else ',' if ',' in first else '\t'
    header = next(csv.reader([first], delimiter=delimiter))
    names = [name.strip().lower() for name in header]
    plain = first.isupper() and set(first) <= set('ACDEFGHIKLMNPQRSTVWY')
    table = not plain and (column is not None or any(n in HEADERS for n in names))
    if table:
        key = column.strip().lower() if column else next(n for n in names if n in HEADERS)
        if key not in names:
            raise ValueError(f'Peptide column {column!r} absent from {path}')
        if len(set(names)) != len(names):
            raise ValueError(f'Duplicate column names in {path}')
        peptide_key = header[names.index(key)]
        for number, row in enumerate(csv.DictReader(lines, delimiter=delimiter), 2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'Malformed peptide table at {path}:{number}')
            protein = next((v for k,v in row.items() if k.strip().lower() in {'protein','protein id','protein_id','accession'}), '')
            flags = [v.strip().lower() for k,v in row.items() if k.strip().lower() in {'decoy','is_decoy','is decoy','reverse'}]
            if protein.startswith(decoy_prefix) or any(v in {'true','1','+','yes'} for v in flags):
                continue
            qkeys = [k for k in row if k.strip().lower().replace('_',' ').replace('-',' ') in {'q value','qvalue','peptide q value','peptide qvalue','global q value'}]
            for key in qkeys:
                value = row[key].strip()
                if value and (not math.isfinite(float(value)) or not 0 <= float(value) <= 1):
                    raise ValueError(f'Invalid q-value in {path}:{number}: {value}')
            original = row.pop(peptide_key)
            sequence = normalize_peptide(original)
            alternatives = [v for k,v in row.items() if k.strip().lower() in HEADERS and v.strip()]
            if any(normalize_peptide(v) != sequence for v in alternatives):
                raise ValueError(f'Conflicting peptide sequence columns in {path}:{number}')
            result = dict(row)
            result['sequence'] = normalize_peptide(original)
            result['pipeline_original_sequence'] = original
            result['pipeline_source_file'] = str(path)
            result['pipeline_source_row'] = number
            yield result
    else:
        # Parse FASTA/plain lists locally so gzip detection never depends on suffix.
        sequences = []
        if first.startswith('>'):
            sequence = []
            for line in lines:
                if line.startswith('>'):
                    if sequence: sequences.append(''.join(sequence))
                    sequence = []
                else:
                    sequence.append(line.strip())
            if sequence: sequences.append(''.join(sequence))
        else:
            sequences = [line.strip() for line in lines]
        for number, sequence in enumerate(sequences, 1):
            yield dict(sequence=normalize_peptide(sequence), pipeline_original_sequence=sequence,
                       pipeline_source_file=str(path), pipeline_source_row=number)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--column')
    p.add_argument('--sample-id', action='append', default=[])
    p.add_argument('--decoy-prefix', default='rev_')
    p.add_argument('inputs', nargs='+', type=Path)
    args = p.parse_args()
    try:
        if args.sample_id and len(args.sample_id) != len(args.inputs):
            raise ValueError('Provide exactly one --sample-id per peptide input')
        rows = []
        for number, path in enumerate(args.inputs):
            for row in records(path, args.column, args.decoy_prefix):
                if args.sample_id:
                    row['pipeline_sample_id'] = args.sample_id[number]
                rows.append(row)
        if not rows:
            raise ValueError('No peptide records found')
        fields = ['sequence'] + sorted(set().union(*(row.keys() for row in rows)) - {'sequence'})
        with args.output.open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    except (ValueError, OSError) as error:
        p.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
