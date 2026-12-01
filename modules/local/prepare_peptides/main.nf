process PREPARE_PEPTIDES {
    conda "${moduleDir}/environment.yml"
    label 'process_single'
    input:
    val sample_ids
    val runtime_fingerprint
    path inputs, stageAs: 'input/input??/*'
    output:
    path 'peptides.tsv', emit: peptides
    path 'versions.yml', emit: versions, topic: versions
    script:
    def q = { value -> PipelineInputs.quote(value) }
    def samples = sample_ids.collect { '--sample-id ' + PipelineInputs.quote(it) }.join(' ')
    def column = task.ext.peptide_column ? "--column ${PipelineInputs.quote(task.ext.peptide_column)}" : ''
    """
    prepare_peptides.py --output peptides.tsv --decoy-prefix ${PipelineInputs.quote(task.ext.decoy_tag)} ${column} ${samples} ${PipelineInputs.values(inputs).collect(q).join(' ')}
    tool_versions.py --process PREPARE_PEPTIDES --tool python3 --output versions.yml
    """

    stub:
    """
    touch peptides.tsv
    printf '{"PREPARE_PEPTIDES":{"python3":"stub"}}\n' > versions.yml
    """
}
