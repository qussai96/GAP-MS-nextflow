process ANNOTATION_PROTEINS {
    conda "${moduleDir}/environment.yml"
    label 'process_single'
    input:
    val runtime_fingerprint
    path annotations, stageAs: 'annotation/input??/*'
    path assembly, stageAs: 'genome/*'
    output:
    path 'proteins.faa', emit: proteins
    path 'versions.yml', emit: versions, topic: versions
    script:
    def aa = PipelineInputs.values(annotations)
    if (!aa) error 'FragPipe needs --fasta_file or at least one annotation'
    """
    annotation_proteins.py --assembly ${PipelineInputs.quote(assembly)} --output proteins.faa ${aa.collect { value -> PipelineInputs.quote(value) }.join(' ')}
    tool_versions.py --process ANNOTATION_PROTEINS --tool python3 --output versions.yml
    """

    stub:
    """
    touch proteins.faa
    printf '{"ANNOTATION_PROTEINS":{"python3":"stub"}}\n' > versions.yml
    """
}
