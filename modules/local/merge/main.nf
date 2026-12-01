process MERGE {
    conda "${moduleDir}/environment.yml"
    label 'process_single'
    input:
    path proteins, stageAs: 'protein/input??/*'
    output:
    path 'combined.faa', emit: proteins
    path 'versions.yml', emit: versions, topic: versions
    script:
    """
    cat ${PipelineInputs.values(proteins).collect { value -> PipelineInputs.quote(value) }.join(' ')} > combined.faa
    test -s combined.faa
    tool_versions.py --process MERGE --tool python3 --output versions.yml
    """

    stub:
    """
    touch combined.faa
    printf '{"MERGE":{"python3":"stub"}}\n' > versions.yml
    """
}
