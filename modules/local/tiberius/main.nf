process TIBERIUS {
    label 'process_high'
    input:
    path assembly
    path model_files, stageAs: 'model/*'
    output:
    path 'tiberius.gtf', emit: annotation
    path 'versions.yml', emit: versions, topic: versions
    script:
    def config = PipelineInputs.values(model_files) ? PipelineInputs.values(model_files)[0] : task.ext.model_cfg_tiberius
    """
    export XDG_CACHE_HOME="\$PWD/.cache"
    ${PipelineInputs.quote(task.ext.tiberius_executable)} --genome ${PipelineInputs.quote(assembly)} --model_cfg ${PipelineInputs.quote(config)} --out tiberius.gtf
    tool_versions.py --process TIBERIUS --tool tiberius.py --output versions.yml
    """

    stub:
    """
    touch tiberius.gtf
    printf '{"TIBERIUS":{"tiberius.py":"stub"}}\n' > versions.yml
    """
}
