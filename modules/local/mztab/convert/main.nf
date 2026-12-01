process MZTAB_CONVERT {
    conda "${moduleDir}/environment.yml"
    label 'process_single'
    input:
    path inputs, stageAs: 'mztab/input??/*'
    output:
    path 'peptides.tsv', emit: peptides
    path 'versions.yml', emit: versions, topic: versions
    script:
    def q = { value -> PipelineInputs.quote(value) }
    """
    mztab_to_tsv.py --output peptides.tsv --min-score ${task.ext.peptide_score} ${PipelineInputs.values(inputs).collect(q).join(' ')}
    tool_versions.py --process MZTAB_CONVERT --tool python3 --output versions.yml
    """

    stub:
    """
    touch peptides.tsv
    printf '{"MZTAB_CONVERT":{"python3":"stub"}}\n' > versions.yml
    """
}
