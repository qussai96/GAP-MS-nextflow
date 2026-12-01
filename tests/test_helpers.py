import csv
import gzip
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'bin'))
from prepare_peptides import records


class PeptideTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def write(self,name,text):
        path=self.root/name;path.write_text(text);return path
    def test_custom_column_preserves_failed_quality(self):
        path=self.write('p.tsv','my_sequence\tq-value\tProtein\nACDEFGK\t0.99\tp1\n')
        row=list(records(path,'my_sequence'))[0]
        self.assertEqual(row['sequence'],'ACDEFGK');self.assertEqual(row['q-value'],'0.99')
        self.assertEqual(row['Protein'],'p1')
    def test_modifications_and_zero_quality_preserved(self):
        row=list(records(self.write('p.tsv','sequence\tq-value\nAC[57.02]DEFGK\t0\n')))[0]
        self.assertEqual(row['sequence'],'ACDEFGK');self.assertEqual(row['q-value'],'0')
        self.assertEqual(row['pipeline_original_sequence'],'AC[57.02]DEFGK')
    def test_gzip_content_without_suffix(self):
        p=self.root/'peptides';p.write_bytes(gzip.compress(b'sequence\tq-value\nACDEFGK\t0.01\n'))
        self.assertEqual(list(records(p))[0]['q-value'],'0.01')
    def test_plain_sequence_is_not_header(self):
        self.assertEqual(list(records(self.write('p.txt','PEPTIDE\nACDEFGK\n')))[0]['sequence'],'PEPTIDE')
    def test_fasta_records(self):
        rows=list(records(self.write('p.fa','>p1\nACD\nEFGK\n>p2\nPEPTIDE\n')))
        self.assertEqual([r['sequence'] for r in rows],['ACDEFGK','PEPTIDE'])
    def test_empty_and_malformed_rejected(self):
        for data in ['', 'sequence\tq-value\nACDEFGK\t0.1\textra\n']:
            with self.subTest(data=data),self.assertRaises(ValueError):
                list(records(self.write('bad.tsv',data)))
    def test_decoy_records_are_not_forwarded(self):
        data='sequence\tProtein\tq-value\nACDEFGK\trev_target\t0.001\nPEPTIDE\ttarget\t0.002\n'
        self.assertEqual([r['sequence'] for r in records(self.write('p.tsv',data))],['PEPTIDE'])
    def test_invalid_quality_and_conflicting_columns_rejected(self):
        for data in ['sequence\tq-value\nACDEFGK\tnan\n','sequence\tq-value\nACDEFGK\t1.5\n','sequence\tPeptide Sequence\nACDEFGK\tPEPTIDE\n']:
            with self.subTest(data=data),self.assertRaises(ValueError):
                list(records(self.write('bad.tsv',data)))
    def test_sample_ids_survive_preparation(self):
        a=self.write('one.tsv','sequence\tq-value\nACDEFGK\t0.99\n')
        b=self.write('two.tsv','sequence\tq-value\nACDEFGK\t0.001\n')
        out=self.root/'merged.tsv'
        subprocess.run([sys.executable,str(ROOT/'bin/prepare_peptides.py'),'--output',str(out),'--sample-id','first','--sample-id','second',str(a),str(b)],check=True)
        with out.open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
        self.assertEqual([(r['pipeline_sample_id'],r['q-value']) for r in rows],[('first','0.99'),('second','0.001')])
    def test_merge_keeps_quality_and_all_records(self):
        a=self.write('one.tsv','sequence\tq-value\nACDEFGK\t0.99\n')
        b=self.write('two.tsv','Peptide Sequence\tq-value\nACDEFGK\t0.001\n')
        out=self.root/'merged.tsv'
        subprocess.run([sys.executable,str(ROOT/'bin/prepare_peptides.py'),'--output',str(out),str(a),str(b)],check=True)
        with out.open() as f:rr=list(csv.DictReader(f,delimiter='\t'))
        self.assertEqual([r['q-value'] for r in rr],['0.99','0.001'])
    def test_mztab_headers_are_resolved_per_file(self):
        a=self.write('a.mztab','PSH\tsequence\tsearch_engine_score[1]\nPSM\tACDEFGK\t0.9\n')
        b=self.write('b.mztab','PSH\tsearch_engine_score[1]\tsequence\nPSM\t0.95\tPEPTIDE\nPSM\t0.1\tAAAAAA\n')
        out=self.root/'mztab.tsv'
        subprocess.run([sys.executable,str(ROOT/'bin/mztab_to_tsv.py'),'--output',str(out),str(a),str(b)],check=True)
        with out.open() as f:rr=list(csv.DictReader(f,delimiter='\t'))
        self.assertEqual([r['sequence'] for r in rr],['ACDEFGK','PEPTIDE'])
        self.assertNotIn('q-value',rr[0])


if __name__ == '__main__':unittest.main()
