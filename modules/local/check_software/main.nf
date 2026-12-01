process CHECK_SOFTWARE {
    conda "${moduleDir}/environment.yml"
    label 'process_single'
    // Recheck the task runtime even with -resume; its content fingerprint enters task keys.
    cache false
    input:
    val requested_runtime
    output:
    path 'runtime.json', emit: runtime
    path 'runtime.json', emit: versions, topic: versions
    script:
    """
    check_gapms.py --output runtime.json
    """

    stub:
    """
    printf '{"CHECK_SOFTWARE":{"runtime":"stub"}}\n' > runtime.json

    """
}
