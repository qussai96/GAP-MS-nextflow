include { FRAGPIPE } from '../../../modules/local/fragpipe'
include { ANNOTATION_PROTEINS } from '../../../modules/local/annotation/proteins'
include { MERGE } from '../../../modules/local/merge'
include { DECOY } from '../../../modules/local/decoy'
workflow FRAGPIPE_WORKFLOW {
    take:
    runtime
    assembly
    annotations
    main:
    if (!params.raw_ms_files || !params.config_tools_folder || !params.fragpipe_workflow)
        error 'FragPipe requires --raw_ms_files, --config_tools_folder (licensed tools), and --fragpipe_workflow'
    def raw = channel.fromPath(params.raw_ms_files, checkIfExists: true).toList()
    def tools = channel.value(file(params.config_tools_folder, checkIfExists: true))
    def wf = channel.value(file(params.fragpipe_workflow, checkIfExists: true))
    if (params.fasta_file) {
        proteins = channel.fromPath(params.fasta_file, checkIfExists: true).toList()
    } else {
        ANNOTATION_PROTEINS(runtime, annotations, assembly)
        proteins = ANNOTATION_PROTEINS.out.proteins.map { path -> [path] }
    }
    MERGE(proteins)
    DECOY(MERGE.out.proteins)
    FRAGPIPE(raw, tools, wf, DECOY.out.database)
    emit:
    peptides = FRAGPIPE.out.peptides
}
