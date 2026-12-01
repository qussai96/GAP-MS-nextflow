#!/usr/bin/env python3
"""Command-contract stand-ins only: these do not test model inference or MS searches."""
import argparse
import csv
import os
from pathlib import Path
import sys

name=Path(sys.argv[0]).name
args=sys.argv[1:]
def value(flag):return args[args.index(flag)+1]
annotation='chr1\tcontract\tCDS\t1\t48\t.\t+\t0\tgene_id "g"; transcript_id "contract";\n'
if '--version' in args:
    print(name+' contract-1.0');sys.exit(0)
if name=='stringtie':
    assert '-p' in args
    Path(value('-o')).write_text('chr1\tcontract\texon\t1\t48\t.\t+\t.\tgene_id "g"; transcript_id "rna1";\n')
elif name=='TransDecoder.LongOrfs':
    assert Path(value('-t')).is_file()
elif name=='TransDecoder.Predict':
    fasta=Path(value('-t'));tid=fasta.read_text().splitlines()[0][1:]
    Path(str(fasta)+'.transdecoder.gff3').write_text(f'{tid}\tcontract\tmRNA\t1\t48\t.\t+\t.\tID=orf1\n{tid}\tcontract\tCDS\t1\t48\t.\t+\t0\tParent=orf1\n')
elif name=='Helixer.py':
    assert Path(value('--fasta-path')).is_file()
    assert value('--species')=='sample'
    Path(value('--gff-output-path')).write_text(annotation)
elif name=='tiberius.py':
    assert Path(value('--genome')).is_file()
    assert value('--model_cfg')
    Path(value('--out')).write_text(annotation)
elif name=='casanovo':
    assert args[0]=='sequence'
    assert Path(args[-1]).is_file()
    Path(value('--output_dir'),value('--output_root')+'.mztab').write_text('PSH\tsequence\tsearch_engine_score[1]\nPSM\tACDEFGK\t0.95\n')
elif name=='ThermoRawFileParser.sh':
    assert Path(value('-i')).is_file();Path(value('-b')).write_text('<mzML/>')
elif name=='fragpipe':
    assert Path(value('--config-tools-folder')).is_dir()
    workflow=Path(value('--workflow')).read_text()
    db=next(l.split('=',1)[1] for l in workflow.splitlines() if l.startswith('database.db-path='))
    assert Path(db).is_file()
    with Path(value('--manifest')).open() as f:
        rows=list(csv.reader(f,delimiter='\t'))
    assert rows and all(len(r)==4 and Path(r[0]).is_file() for r in rows)
    out=Path(value('--workdir'));out.mkdir()
    prefix=next(l.split('=',1)[1] for l in workflow.splitlines() if l.startswith('database.decoy-tag='))
    (out/'combined_peptide.tsv').write_text(f'Peptide Sequence\tProtein\nACDEFGK\ttarget\nPEPTIDE\t{prefix}target\n')
elif name=='philosopher':
    if args[0]=='database':
        data=Path(value('--custom')).read_text();Path('generated.fas').write_text(data)
elif name=='gffread':
    assert Path(args[0]).is_file() and Path(value('-g')).is_file()
    Path(value('-y')).write_text('>contract\nMACDEFGKACDEFGH\n')
else:raise SystemExit('Unknown contract tool '+name)
