process CASANOVO {
    label 'process_high'
    tag meta.id
    input:
    tuple val(meta), path(spectra)
    output:
    path 'prediction.mztab', emit: mztab
    path 'versions.yml', emit: versions, topic: versions
    script:
    """
    export XDG_CACHE_HOME="\$PWD/.cache"
    export MPLCONFIGDIR="\$PWD/.cache/matplotlib"
    casanovo sequence --output_dir . --output_root prediction ${PipelineInputs.quote(spectra)}
    tool_versions.py --process CASANOVO --tool casanovo --output versions.yml
    """

    stub:
    """
    touch prediction.mztab
    printf '{"CASANOVO":{"casanovo":"stub"}}\n' > versions.yml
    """
}
