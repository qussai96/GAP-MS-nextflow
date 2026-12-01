process DECOY {
    label 'process_single'
    input:
    path proteins
    output:
    path 'database.fasta', emit: database
    path 'versions.yml', emit: versions, topic: versions
    script:
    def contam = task.ext.add_contaminants ? '--contam' : ''
    """
    if grep -q '^>${task.ext.decoy_tag}' ${PipelineInputs.quote(proteins)}; then
        cp ${PipelineInputs.quote(proteins)} database.fasta
    else
        philosopher workspace --init
        philosopher database --custom ${PipelineInputs.quote(proteins)} --prefix ${PipelineInputs.quote(task.ext.decoy_tag)} ${contam}
        philosopher workspace --clean
        files=( *.fas )
        test "\${#files[@]}" -eq 1
        mv "\${files[0]}" database.fasta
    fi
    tool_versions.py --process DECOY --tool philosopher --output versions.yml
    """

    stub:
    """
    touch database.fasta
    printf '{"DECOY":{"philosopher":"stub"}}\n' > versions.yml
    """
}
