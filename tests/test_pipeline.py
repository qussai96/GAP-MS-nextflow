"""Real Nextflow/GAP-MS tests; optional upstream tools use explicit contract stand-ins."""
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
ENABLED=os.environ.get('GAPMS_RUN_INTEGRATION')=='1'


@unittest.skipUnless(ENABLED,'set GAPMS_RUN_INTEGRATION=1 to run real Nextflow/GAP-MS tests')
class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nextflow=os.environ.get('NEXTFLOW_BIN',shutil.which('nextflow'))
        if not cls.nextflow:raise RuntimeError('Nextflow missing: requested integration tests cannot run')
        cls.artifacts=Path(os.environ.get('GAPMS_TEST_ARTIFACTS', tempfile.mkdtemp(prefix='gapms-nf-tests-'))).absolute()
        cls.artifacts.mkdir(parents=True,exist_ok=True)
    def setUp(self):
        self.base=self.artifacts/self._testMethodName;self.base.mkdir(exist_ok=True)
        self.inputs=self.base/'input files with spaces';self.inputs.mkdir(exist_ok=True)
        for p in (ROOT/'tests/fixtures').iterdir():shutil.copy2(p,self.inputs/p.name)
        self.params=dict(genome_fasta=str(self.inputs/'genome.fa'),peptides=str(self.inputs/'peptides.tsv'),
                         annotations=[str(self.inputs/'reference.gtf')],outdir=str(self.base/'output files'),threads=1)
        self.work=self.base/'work';self.launch=self.base/'launch';self.launch.mkdir(exist_ok=True)
        self.count=0
        self.extra_env={}
    def run_pipeline(self,updates=None,resume=False,success=True):
        params=self.params| (updates or {})
        self.count+=1
        pf=self.base/f'params{self.count}.json';pf.write_text(json.dumps(params))
        trace=self.base/f'trace{self.count}.tsv'
        resources=self.base/'resources.config'
        resources.write_text("process.resourceLimits = [cpus: 1, memory: '2 GB', time: '10m']\n")
        cmd=[self.nextflow,'run',str(ROOT),'-c',str(resources),'-ansi-log','false','-work-dir',str(self.work),'-params-file',str(pf),'-with-trace',str(trace)]
        if resume:cmd+=['-resume']
        result=subprocess.run(cmd,cwd=self.launch,env={**os.environ,**self.extra_env,'NXF_OFFLINE':'true'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=300)
        (self.base/f'run{self.count}.log').write_text(result.stdout)
        if success:self.assertEqual(result.returncode,0,result.stdout[-12000:])
        else:self.assertNotEqual(result.returncode,0,result.stdout)
        return result,trace,Path(params['outdir'])/'gapms/results'
    def rows(self,path):
        with path.open() as f:return list(csv.DictReader(f,delimiter='\t'))
    def test_standard_samplesheet_interface(self):
        sheet=self.inputs/'samplesheet.csv'
        with sheet.open('w') as f:
            writer=csv.writer(f);writer.writerow(['sample','peptides']);writer.writerow(['run1',str(self.inputs/'peptides.tsv')])
        _,_,out=self.run_pipeline(dict(input=str(sheet),fasta=self.params['genome_fasta'],genome_fasta=None,gtf=self.params['annotations'],annotations=[],peptides=None))
        summary=json.loads((out/'diagnostics/reports/summary.json').read_text())
        self.assertEqual(summary['mapping']['mapped_peptides'],3)
        identifications=(out/'diagnostics/mapping/peptide_identifications.tsv').read_text()
        self.assertIn('run1',identifications)
        provenance=json.loads((out.parents[1]/'pipeline_info/samplesheet.json').read_text())
        self.assertEqual(provenance[0]['sample'],'run1')
        self.assertEqual(summary['mapping']['analysis_mapped_peptides'],2)
    def test_invalid_samplesheet_fails_before_mapping(self):
        sheet=self.inputs/'samplesheet.csv';sheet.write_text('sample,peptides\nmissing,/does/not/exist.tsv\n')
        result,_,_=self.run_pipeline(dict(input=str(sheet),peptides=None),success=False)
        self.assertNotIn('Submitted process >',result.stdout)
    def test_native_reference_and_resume(self):
        _,_,out=self.run_pipeline()
        self.assertTrue((out/'report.html').is_file())
        manifest=json.loads((out/'diagnostics/run_manifest.json').read_text())
        self.assertEqual(manifest['status'],'completed')
        rows=self.rows(out/'diagnostics/mapping/mapped_peptides.tsv')
        self.assertIn('ACDEFGK',{r['peptide'] for r in rows})
        original=hashlib.sha256((out/'peptides.bed').read_bytes()).hexdigest()
        _,trace,_=self.run_pipeline(resume=True)
        statuses=self.rows(trace)
        self.assertTrue(any(r['name'].endswith(':GAPMS') and r['status']=='CACHED' for r in statuses),statuses)
        self.assertEqual(hashlib.sha256((out/'peptides.bed').read_bytes()).hexdigest(),original)
        versions=json.loads((out.parent/'versions.yml').read_text())['GAPMS']
        import gapms_v1,peplocus
        self.assertEqual(versions['gapms'],gapms_v1.__version__);self.assertEqual(versions['peplocus'],peplocus.__version__)
    def test_mapping_without_annotation_and_nontryptic(self):
        _,_,out=self.run_pipeline(dict(annotations=[]))
        default=json.loads((out/'diagnostics/reports/summary.json').read_text())
        _,_,other=self.run_pipeline(dict(annotations=[],non_tryptic=True,outdir=str(self.base/'nontryptic')))
        nontryptic=json.loads((other/'diagnostics/reports/summary.json').read_text())
        self.assertGreater(nontryptic['mapping']['analysis_mapped_peptides'],default['mapping']['analysis_mapped_peptides'])
        self.assertFalse((out/'supported_genes.gtf').exists())
    def test_input_basenames_with_spaces_and_quotes(self):
        updates={}
        for param,name in [('genome_fasta','genome.fa'),('peptides','peptides.tsv')]:
            target=self.inputs/("space literal's "+name)
            shutil.copy2(self.inputs/name,target);updates[param]=str(target)
        target=self.inputs/"space literal's annotation.gtf"
        shutil.copy2(self.inputs/'reference.gtf',target);updates['annotations']=[str(target)]
        _,_,out=self.run_pipeline(updates)
        self.assertTrue((out/'report.html').is_file())
    def test_multiple_annotations_same_basename(self):
        second=self.inputs/'another';second.mkdir();shutil.copy2(self.inputs/'alternative.gff3',second/'reference.gtf')
        _,_,out=self.run_pipeline(dict(annotations=[str(self.inputs/'reference.gtf'),str(second/'reference.gtf')]))
        self.assertTrue((out/'consensus.gff3').is_file())
        sources=self.rows(out/'diagnostics/reports/annotation_sources.tsv')
        self.assertEqual(len(sources),2);self.assertEqual(len({r['source'] for r in sources}),2)
    def test_gzip_without_suffix(self):
        path=self.inputs/'compressed.annotation';path.write_bytes(gzip.compress((self.inputs/'reference.gtf').read_bytes()))
        _,_,out=self.run_pipeline(dict(annotations=[str(path)]))
        self.assertTrue((out/'report.html').is_file())
        self.assertEqual(float(self.rows(out/'all_proteins_scores.tsv')[0]['transcript_score']),7.5)
    def test_custom_column_quality_is_preserved(self):
        path=self.inputs/'custom.tsv';path.write_text('custom_peptide\tq-value\nACDEFGK\t0.99\n')
        _,_,out=self.run_pipeline(dict(peptides=str(path),peptide_column='custom_peptide'))
        mapping=self.rows(out/'diagnostics/mapping/mapped_peptides.tsv')
        self.assertTrue(mapping);self.assertEqual({r['identification_quality'] for r in mapping},{'qvalue_fail'})
        self.assertEqual((out/'supported_genes.gtf').read_text(),'')
    def test_merge_multiple_peptide_inputs(self):
        a=self.inputs/'one.tsv';a.write_text('sequence\tq-value\nACDEFGK\t0.9\n')
        b=self.inputs/'two.tsv';b.write_text('Peptide Sequence\tq-value\nACDEFGK\t0.001\n')
        _,_,out=self.run_pipeline(dict(peptides=[str(a),str(b)]))
        rows=self.rows(out/'diagnostics/mapping/peptide_identifications.tsv')
        self.assertEqual(len(rows),2)
        self.assertEqual({r['identification_quality'] for r in self.rows(out/'diagnostics/mapping/mapped_peptides.tsv')},{'qvalue_pass'})
    def test_precomputed_mztab(self):
        path=self.inputs/'predictions.mztab';path.write_text('PSH\tsequence\tsearch_engine_score[1]\nPSM\tACDEFGK\t0.95\n')
        _,_,out=self.run_pipeline(dict(peptides=None,peptide_identification='casanovo',mzTab_casanovo=str(path)))
        self.assertTrue((out/'report.html').is_file())
        self.assertEqual({r['identification_quality'] for r in self.rows(out/'diagnostics/mapping/mapped_peptides.tsv')},{'unknown'})
    def contract_tools(self):
        directory=self.base/'contract tools';directory.mkdir(exist_ok=True)
        for name in ['Helixer.py','tiberius.py','casanovo','ThermoRawFileParser.sh','fragpipe','philosopher','gffread','stringtie','TransDecoder.LongOrfs','TransDecoder.Predict']:
            path=directory/name;path.symlink_to(ROOT/'tests/contracts/tool.py')
        self.extra_env={'PATH':str(directory)+os.pathsep+os.environ['PATH']}
    def test_predictor_command_contracts(self):
        self.contract_tools()
        for tool,extras in [('helixer',dict(lineage_helixer='land_plant')),('tiberius',dict(model_cfg_tiberius='angiosperms'))]:
            with self.subTest(tool=tool):
                _,_,out=self.run_pipeline(dict(genome_option=tool,annotations=[],outdir=str(self.base/tool),**extras))
                self.assertTrue((out/'report.html').is_file())
                sources=self.rows(out/'diagnostics/reports/annotation_sources.tsv')
                self.assertEqual(len(sources),1)
    def test_raw_casanovo_command_contract(self):
        self.contract_tools()
        raw=self.inputs/'spectra raw file.RAW';raw.write_text('contract fixture')
        _,trace,out=self.run_pipeline(dict(peptides=None,peptide_identification='casanovo',raw_ms_files=str(raw)))
        self.assertTrue((out/'report.html').is_file())
        names={r['name'].split(':')[-1].split(' (')[0] for r in self.rows(trace)}
        self.assertTrue({'THERMORAWFILEPARSER','CASANOVO','MZTAB_CONVERT','PREPARE_PEPTIDES','GAPMS'} <= names)
    def test_fragpipe_command_contract(self):
        self.contract_tools()
        raw=self.inputs/'spectra file.mzML';raw.write_text('<mzML/>')
        tools=self.inputs/'licensed tools';tools.mkdir()
        (tools/'MSFragger.jar').write_text('contract fixture')
        wf=self.inputs/'search.workflow';wf.write_text('database.db-path=old\n')
        _,_,out=self.run_pipeline(dict(peptides=None,peptide_identification='fragpipe',raw_ms_files=str(raw),config_tools_folder=str(tools),fragpipe_workflow=str(wf),decoy_tag='DECOY_'))
        self.assertTrue((out/'report.html').is_file())
        queries=(out/'diagnostics/mapping/queries.txt').read_text()
        self.assertIn('ACDEFGK',queries);self.assertNotIn('PEPTIDE',queries)
    def test_bam_index_and_reconstruction_command_contract(self):
        import pysam
        self.contract_tools()
        bam=self.inputs/'reads with spaces.bam'
        with pysam.AlignmentFile(str(bam),'wb',header={'HD':{'VN':'1.6','SO':'coordinate'},'SQ':[{'SN':'chr1','LN':48}]}) as f:
            read=pysam.AlignedSegment();read.query_name='r1';read.flag=0;read.reference_id=0;read.reference_start=0;read.mapping_quality=60
            read.query_sequence='A'*30;read.cigarstring='30M';read.query_qualities=pysam.qualitystring_to_array('I'*30);f.write(read)
        index=self.inputs/'custom index.bai';pysam.index(str(bam),str(index))
        _,_,out=self.run_pipeline(dict(rna_seq_bam=str(bam),bam_index=str(index),annotations=[str(self.inputs/'reference.gtf'),str(self.inputs/'alternative.gff3')],rna_library='firststrand'))
        manifest=json.loads((out/'diagnostics/run_manifest.json').read_text())
        self.assertEqual(manifest['consensus_bam_index'],'input_index')
        self.assertTrue((out/'diagnostics/transcripts/rnaseq_junctions.tsv').exists())
        self.assertFalse(Path(str(bam)+'.bai').exists())
        _,_,auto=self.run_pipeline(dict(rna_seq_bam=str(bam),annotations=[str(self.inputs/'reference.gtf'),str(self.inputs/'alternative.gff3')],outdir=str(self.base/'auto-index')))
        auto_manifest=json.loads((auto/'diagnostics/run_manifest.json').read_text())
        self.assertEqual(auto_manifest['consensus_bam_index'],'built_in_work_directory_from_hard_link_of_input_BAM')
        self.assertFalse(Path(str(bam)+'.bai').exists())
    def test_output_reuse_is_safe(self):
        self.run_pipeline()
        result,_,_=self.run_pipeline(success=False)
        self.assertIn('Output already contains',result.stdout)
        result,_,_=self.run_pipeline(dict(non_tryptic=True),resume=True,success=False)
        self.assertIn('different parameters',result.stdout)
        original=self.inputs/'peptides.tsv'
        stat=original.stat()
        data=original.read_text().replace('0.001','0.009')
        original.write_text(data)
        os.utime(original,ns=(stat.st_atime_ns,stat.st_mtime_ns))
        result,_,_=self.run_pipeline(resume=True,success=False)
        self.assertIn('Input content changed',result.stdout)
        _,trace,out=self.run_pipeline(dict(outdir=str(self.base/'changed-input')),resume=True)
        self.assertTrue(any(r['name'].endswith(':PREPARE_PEPTIDES') and r['status']=='COMPLETED' for r in self.rows(trace)))
        self.assertIn('0.009',(out/'diagnostics/mapping/peptide_identifications.tsv').read_text())
    def test_runtime_changes_invalidate_cache_safely(self):
        import gapms_v1
        self.run_pipeline()
        copied=self.base/'runtime';copied.mkdir()
        shutil.copytree(Path(gapms_v1.__file__).parent,copied/'gapms_v1')
        with (copied/'gapms_v1/__init__.py').open('a') as f:f.write('\n# cache-invalidation contract probe\n')
        self.extra_env['PYTHONPATH']=str(copied)
        result,_,_=self.run_pipeline(resume=True,success=False)
        self.assertIn('Core software changed',result.stdout)
        _,trace,_=self.run_pipeline(dict(outdir=str(self.base/'new-runtime-results')),resume=True)
        self.assertTrue(any(r['name'].endswith(':GAPMS') and r['status']=='COMPLETED' for r in self.rows(trace)))
    def test_invalid_inputs_fail_early(self):
        (self.inputs/'$unsafe.fa').write_text('>c\nATG\n')
        for update,message in [(dict(genome_option='wrong'),'genome_option'),(dict(genome_fasta=str(self.inputs/'missing.fa')),'missing.fa'),(dict(threads=0),'threads'),(dict(peptides=None),'peptides'),(dict(surprise_option=True),'Unknown pipeline'),(dict(genome_fasta=str(self.inputs/'$unsafe.fa')),'Unsupported shell-control')]:
            with self.subTest(update=update):
                result,_,_=self.run_pipeline(update,success=False)
                self.assertIn(message,result.stdout)
                self.assertNotIn('Submitted process > QUSSAI96_GAPMS:GAPMS:GAPMS',result.stdout)
    def test_gapms_failure_is_not_published(self):
        bad=self.inputs/'bad.gtf';bad.write_text('malformed annotation\n')
        result,_,out=self.run_pipeline(dict(annotations=[str(bad)]),success=False)
        self.assertFalse((out/'report.html').exists())
        self.assertIn(':GAPMS:GAPMS',result.stdout)
    def test_task_failure_propagates(self):
        bad=self.inputs/'malformed.tsv';bad.write_text('sequence\nNOT_A_PEPTIDE!\n')
        result,_,out=self.run_pipeline(dict(peptides=str(bad)),success=False)
        self.assertFalse((out/'report.html').exists())
        self.assertIn('PREPARE_PEPTIDES',result.stdout)


if __name__=='__main__':unittest.main()
