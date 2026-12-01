process VARUS {
    label 'process_medium'
    input:
    path assembly
    path taxonomy
    output:
    path 'VARUS.bam', emit: bam
    path 'versions.yml', emit: versions, topic: versions
    script:
    """
    species=\$(cat ${PipelineInputs.quote(taxonomy)})
    varus runlist "\$species" --outdir .
    varus index ${PipelineInputs.quote(assembly)} --outdir genome_idx --threads ${task.cpus}
    varus run "\$species" ${PipelineInputs.quote(assembly)} --runlist Runlist.tsv --index genome_idx/hisatidx --outdir . --threads ${task.cpus} --keep-bam --max-batches ${task.ext.varus_max_batches}
    test -s VARUS.bam
    tool_versions.py --process VARUS --tool varus --output versions.yml
    """

    stub:
    """
    touch VARUS.bam
    printf '{"VARUS":{"varus":"stub"}}\n' > versions.yml
    """
}
