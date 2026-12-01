#!/usr/bin/env python3
"""Build the search FASTA with the same annotation/phase parser as GAP-MS."""
import argparse
from pathlib import Path
import pysam
from peplocus.io import prepare_reference
from gapms_v1.models import load_models, write_proteins


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--assembly',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('annotations',nargs='+',type=Path)
    args=p.parse_args()
    try:
        genome,index,lengths=prepare_reference(args.assembly,Path('reference-index'))
        models=[]
        with pysam.FastaFile(genome,filepath_index=index) as reference:
            for i,path in enumerate(args.annotations,1):
                models.extend(load_models(path,f'A{i:02d}_{path.name}',reference,lengths,infer_stops=True))
        if not any(m.protein for m in models):raise ValueError('Annotations contain no translated coding models for FragPipe; supply --fasta_file')
        write_proteins(models,args.output)
    except (ValueError,OSError) as error:p.exit(1,f'{error}\n')


if __name__=='__main__':main()
