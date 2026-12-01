process FRAGPIPE {
    label 'process_high'
    stageInMode 'copy'
    input:
    path spectra, stageAs: 'spectra/input??/*'
    path tools, stageAs: 'config-tools'
    path workflow_file, stageAs: 'input.workflow'
    path database
    output:
    path 'fragpipe/combined_peptide.tsv', emit: peptides
    path 'fragpipe', emit: results
    path 'versions.yml', emit: versions, topic: versions
    script:
    def files = PipelineInputs.values(spectra)
    def manifest = files.withIndex().collect { f, i ->
        "printf '%s\\t%s\\t%s\\t%s\\n' \"\$PWD/${f.toString()}\" experiment ${i+1} ${PipelineInputs.quote(task.ext.mode_type)} >> manifest.fp-manifest"
    }.join('\n')
    """
    export HOME="\$PWD"
    mkdir -p .cache
    export XDG_CACHE_HOME="\$PWD/.cache"
    cp input.workflow search.workflow
    sed -i '/^database\\.db-path=/d; /^database\\.decoy-tag=/d' search.workflow
    printf 'database.db-path=%s/%s\\n' "\$PWD" ${PipelineInputs.quote(database)} >> search.workflow
    printf 'database.decoy-tag=%s\\n' ${PipelineInputs.quote(task.ext.decoy_tag)} >> search.workflow
    : > manifest.fp-manifest
    ${manifest}
    fp=${PipelineInputs.quote(task.ext.fragpipe_executable)}
    if ! command -v "\$fp" >/dev/null 2>&1; then
        candidates=( /fragpipe_bin/fragpipe-*/fragpipe-*/bin/fragpipe )
        test "\${#candidates[@]}" -eq 1 && test -x "\${candidates[0]}"
        fp="\${candidates[0]}"
    fi
    "\$fp" --headless --ram ${Math.max(1, task.memory.toGiga())} --threads ${task.cpus} \
        --workflow search.workflow --manifest manifest.fp-manifest --workdir fragpipe \
        --config-tools-folder "\$PWD/config-tools"
    tool_versions.py --process FRAGPIPE --tool fragpipe --output versions.yml
    """

    stub:
    """
    mkdir -p fragpipe; touch fragpipe/combined_peptide.tsv
    printf '{"FRAGPIPE":{"fragpipe":"stub"}}\n' > versions.yml
    """
}
