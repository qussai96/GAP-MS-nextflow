process HELIXER {
    label 'process_high'
    input:
    path assembly
    output:
    path 'helixer.gff3', emit: annotation
    path 'versions.yml', emit: versions, topic: versions
    script:
    """
    export XDG_CACHE_HOME="\$PWD/.cache"
    export TMPDIR="\$PWD/tmp"
    mkdir -p "\$TMPDIR" models
    Helixer.py --fasta-path ${PipelineInputs.quote(assembly)} --species ${PipelineInputs.quote(task.ext.species)} \
        --lineage ${PipelineInputs.quote(task.ext.lineage_helixer)} --downloaded-model-path models --gff-output-path helixer.gff3
    tool_versions.py --process HELIXER --tool Helixer.py --output versions.yml
    """

    stub:
    """
    touch helixer.gff3
    printf '{"HELIXER":{"Helixer.py":"stub"}}\n' > versions.yml
    """
}
