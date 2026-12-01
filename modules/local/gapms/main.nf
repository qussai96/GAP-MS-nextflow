process GAPMS {
    conda "${moduleDir}/environment.yml"
    label 'process_high'
    input:
    val runtime_fingerprint
    path peptides, stageAs: 'peptides/*'
    path annotations, stageAs: 'annotations/annotation??/*'
    path assembly, stageAs: 'assembly/*'
    path rna, stageAs: 'rna/*'

    output:
    path 'results', emit: results
    path 'versions.yml', emit: versions, topic: versions


    script:
    def q = { value -> PipelineInputs.quote(value) }
    def command = [ '-a', assembly, '-p', peptides, '-o', 'results', '-t', task.cpus,
        '--min-length', task.ext.min_length, '--genetic-code', task.ext.genetic_code,
        '--max-peptide-qvalue', task.ext.max_peptide_qvalue, '--rna-library', task.ext.rna_library]
    PipelineInputs.values(annotations).each { command += ['-g', it] }
    def bams = PipelineInputs.values(rna).findAll { entry -> entry.name.toLowerCase().endsWith('.bam') }
    if (bams.size() > 1) error 'GAPMS accepts at most one BAM'
    def sidecars = PipelineInputs.values(rna).findAll { entry -> entry.name.endsWith('.bai') || entry.name.endsWith('.csi') }
    def stageRna = ''
    if (bams) {
        // GAP-MS resolves symlinks before finding indexes. Materialize a task-local
        // regular file (hard-link when possible, copy across filesystems).
        stageRna = "ln -L ${PipelineInputs.quote(bams[0])} local_rna.bam 2>/dev/null || cp ${PipelineInputs.quote(bams[0])} local_rna.bam"
        if (sidecars) {
            def suffix = sidecars[0].name.endsWith('.csi') ? '.csi' : '.bai'
            stageRna += "\nln -s ${PipelineInputs.quote(sidecars[0])} local_rna.bam${suffix}"
        }
        command += ['-b', 'local_rna.bam']
    }
    if (task.ext.non_tryptic) command += '--non-tryptic'
    if (task.ext.rescue_one_edit) command += '--rescue-one-edit'
    if (task.ext.keep_work) command += '--keep-work'
    """
    export MPLCONFIGDIR="\$PWD/.cache/matplotlib"
    export XDG_CACHE_HOME="\$PWD/.cache"
    ${stageRna}
    run_gapms.py --versions versions.yml -- ${command.collect(q).join(' ')}
    """

    stub:
    """
    mkdir -p results; touch results/report.html
    printf '{"GAPMS":{"python3":"stub"}}\n' > versions.yml
    """
}
