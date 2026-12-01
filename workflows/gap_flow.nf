include { samplesheetToList } from 'plugin/nf-schema'
include { softwareVersionsToYAML } from '../subworkflows/nf-core/utils_nfcore_pipeline'
include { CHECK_SOFTWARE } from '../modules/local/check_software'
include { GAPMS } from '../modules/local/gapms'
include { PREPARE_PEPTIDES } from '../modules/local/prepare_peptides'
include { GENE_PREDICTION } from '../subworkflows/local/gene_prediction'
include { CASANOVO_WORKFLOW } from '../subworkflows/local/casanovo_workflow'
include { FRAGPIPE_WORKFLOW } from '../subworkflows/local/fragpipe_workflow'
include { VARUS_WORKFLOW } from '../subworkflows/local/varus_workflow'

// Resolve paths once, preserving spaces and retaining optional inputs as empty lists.
def resolveFiles(value, String label) {
    def result = []
    PipelineInputs.values(value).each { pattern ->
        def found = file(pattern.toString(), checkIfExists: true)
        PipelineInputs.values(found).each { path ->
            if (path.toString() =~ /[\$`\n\r\t]/) error "Unsupported shell-control character in ${label} path: Nextflow cannot stage this filename safely"
            if (!java.nio.file.Files.isRegularFile(path)) error "${label} is not a regular file: ${path}"
            result << path.toAbsolutePath().normalize()
        }
    }
    if (result.toSet().size() != result.size()) error "Duplicate ${label} input"
    return result
}

// Full checksums prevent -resume from mixing changed data at unchanged path names.
def snapshotInputs(Map p, List peptideInputs) {
    def selected = peptideInputs.collect { file(it.toString(), checkIfExists: true) }
    ['input','fasta','gtf','genome_fasta','peptides','annotations','prediction_gff_file','ref_gtf','rna_seq_bam','bam_index',
     'mzTab_casanovo','raw_ms_files','fasta_file','fragpipe_workflow','config_tools_folder'].each { key ->
        PipelineInputs.values(p[key]).each { pattern ->
            selected.addAll(PipelineInputs.values(file(pattern.toString(), checkIfExists: true)))
        }
    }
    if (!(p.peptide_identification.toString().toLowerCase() in ['provided','casanovo','fragpipe']))
        selected.addAll(PipelineInputs.values(file(p.peptide_identification.toString(), checkIfExists: true)))
    if (p.model_cfg_tiberius && file(p.model_cfg_tiberius.toString()).isFile()) selected << file(p.model_cfg_tiberius.toString())
    if (p.rna_seq_bam) {
        PipelineInputs.values(file(p.rna_seq_bam.toString(),checkIfExists:true)).each { bam ->
            [bam.toString()+'.bai',bam.toString().replaceAll(/(?i)\.bam$/,'.bai'),
             bam.toString()+'.csi',bam.toString().replaceAll(/(?i)\.bam$/,'.csi')].each { name ->
                if (file(name).isFile()) selected << file(name)
            }
        }
    }
    def files = []
    selected.each { path ->
        if (path.toString() =~ /[\$`\n\r\t]/) error 'Unsupported shell-control character in input path: Nextflow cannot stage this filename safely'
        def real = path.toRealPath()
        if (java.nio.file.Files.isDirectory(real)) {
            java.nio.file.Files.walk(real).withCloseable { stream ->
                stream.filter { entry -> java.nio.file.Files.isRegularFile(entry) }.forEach { entry -> files << entry }
            }
        } else files << real
    }
    return files.unique().sort { path -> path.toString() }.collect { path ->
        PipelineInputs.identity(path)
    }
}

workflow GAP_FLOW {
    main:
    def schema = new groovy.json.JsonSlurper().parseText(file("${projectDir}/nextflow_schema.json").text)
    def allowed = schema.$defs.values().collectMany { group -> group.properties.keySet() }.toSet()
    PipelineInputs.validate(params, allowed)
    if (workflow.profile.tokenize(',').any { it in ['conda', 'mamba'] } &&
        (params.genome_option.toString().toLowerCase() != 'none' || params.peptide_identification != 'provided' || params.taxID)) {
        error 'The Conda profiles support supplied peptides and annotations, including BAM reconstruction. Prediction, MS identification and pyVARUS require a container profile or a native installation; see docs/usage.md.'
    }
    def samplesheet = params.input ? samplesheetToList(params.input, "${projectDir}/assets/schema_input.json") : []
    def sheetPeptides = samplesheet.collect { row -> row[1] }
    if (sheetPeptides.toSet().size() != sheetPeptides.size()) error 'A peptide file appears more than once in --input'
    if (params.input) {
        def sampleIds = samplesheet.collect { row -> row[0].id }
        if (sampleIds.toSet().size() != sampleIds.size()) error 'Duplicate sample identifier in --input'
    }
    if (params.taxID && workflow.containerEngine && !params.varus_container)
        error 'VARUS requires --varus_container with a container profile'
    if (workflow.containerEngine == 'docker' && params.gapms_container.toString().startsWith('oras://'))
        error 'The published GAP-MS image is a SIF/ORAS artifact, not a Docker image. Build containers/Dockerfile and set --gapms_container to that Docker tag.'
    def outputRoot = file(params.outdir.toString()).toAbsolutePath().normalize()
    if (outputRoot.toString() =~ /[\$`\n\r\t]/) error 'Unsupported shell-control character in --outdir'
    def marker = outputRoot.resolve('pipeline_info/parameters.json')
    def inputIdentities = snapshotInputs(params, sheetPeptides)
    def runParameters = params.findAll { key, value -> key != 'trace_report_suffix' }.collectEntries { key, value -> [key, value] }
    if (java.nio.file.Files.exists(outputRoot.resolve('gapms/results'))) {
        if (!workflow.resume) error 'Output already contains GAP-MS results; choose a new --outdir or use -resume'
        if (!java.nio.file.Files.exists(marker)) error 'Cannot resume: output lacks pipeline parameter provenance'
        def previous = new groovy.json.JsonSlurper().parseText(marker.text)
        if (previous.parameters != runParameters) error 'Cannot reuse output with different parameters; choose a new --outdir'
        if (previous.input_identities != inputIdentities) error 'Input content changed; choose a new --outdir to avoid mixing old and new results'
    }
    java.nio.file.Files.createDirectories(marker.parent)
    marker.text = groovy.json.JsonOutput.prettyPrint(groovy.json.JsonOutput.toJson([
        pipeline_version: workflow.manifest.version, nextflow_version: nextflow.version.toString(),
        parameters: runParameters, input_identities: inputIdentities
    ])) + '\n'
    if (params.input) {
        def provenance = samplesheet.collect { row -> [sample: row[0].id, peptides: row[1].toString()] }
        outputRoot.resolve('pipeline_info/samplesheet.json').text = groovy.json.JsonOutput.prettyPrint(groovy.json.JsonOutput.toJson(provenance)) + '\n'
    }
    CHECK_SOFTWARE(channel.value(params.gapms_container))
    def runtime = CHECK_SOFTWARE.out.runtime.map { record ->
        def runtimeMarker = outputRoot.resolve('pipeline_info/software.json')
        if (java.nio.file.Files.exists(outputRoot.resolve('gapms/results')) && java.nio.file.Files.exists(runtimeMarker) && runtimeMarker.text != record.text)
            error 'Core software changed; choose a new --outdir to avoid mixing old and new results'
        runtimeMarker.text = record.text
        record.text
    }
    def assemblies = resolveFiles(params.fasta ?: params.genome_fasta, 'assembly')
    if (assemblies.size() != 1) error '--genome_fasta must select exactly one file'
    def assembly = channel.value(assemblies[0])
    def givenAnnotations = resolveFiles(PipelineInputs.values(params.gtf) + PipelineInputs.values(params.annotations) + PipelineInputs.values(params.prediction_gff_file) + PipelineInputs.values(params.ref_gtf), 'annotation')
    def annotations = channel.value(givenAnnotations)
    if (params.genome_option.toString().toLowerCase() != 'none') {
        GENE_PREDICTION(assembly)
        annotations = GENE_PREDICTION.out.annotation.map { annotation -> givenAnnotations + [annotation] }
    }
    def bamFiles = resolveFiles(params.rna_seq_bam, 'BAM')
    if (bamFiles && !bamFiles[0].name.toLowerCase().endsWith('.bam')) error '--rna_seq_bam must be a .bam file'
    if (bamFiles.size() > 1) error '--rna_seq_bam must select exactly one BAM'
    def indexes = resolveFiles(params.bam_index, 'BAM index')
    if (indexes.size() > 1) error '--bam_index must select exactly one index'
    // GAP-MS uses <bam>.bai or <stem>.bai. Stage a supplied/discovered index with BAM.
    if (bamFiles && !indexes) {
        def b = bamFiles[0]
        def candidates = [file(b.toString()+'.bai'), file(b.toString().replaceAll(/(?i)\.bam$/,'.bai')), file(b.toString()+'.csi'), file(b.toString().replaceAll(/(?i)\.bam$/,'.csi'))]
        indexes = candidates.findAll { path -> path.exists() }.take(1)
    }
    if (indexes && !(indexes[0].name.endsWith('.bai') || indexes[0].name.endsWith('.csi'))) error '--bam_index must be a .bai or .csi file'
    def bam = channel.value(bamFiles + indexes)
    if (params.taxID) {
        VARUS_WORKFLOW(assembly)
        bam = VARUS_WORKFLOW.out.bam.map { path -> [path] }
    }
    def method = params.peptide_identification.toString().toLowerCase()
    def peptideFiles = sheetPeptides ?: params.peptides
    // Compatibility: the old --peptide_identification PATH spelling still works.
    if (!(method in ['provided','casanovo','fragpipe'])) {
        if (params.peptides) error 'Choose --peptides or --peptide_identification PATH, not both'
        peptideFiles = params.peptide_identification
        method = 'provided'
    }
    def peptides
    if (method == 'provided') {
        if (!peptideFiles) error '--peptides is required when --peptide_identification is provided'
        def supplied = resolveFiles(peptideFiles, 'peptide')
        peptides = channel.value(supplied)
    } else {
        if (peptideFiles) error '--peptides cannot be combined with a peptide identification tool'
        if (method == 'casanovo') {
            CASANOVO_WORKFLOW()
            peptides = CASANOVO_WORKFLOW.out.peptides.map { path -> [path] }
        } else {
            FRAGPIPE_WORKFLOW(runtime, assembly, annotations)
            peptides = FRAGPIPE_WORKFLOW.out.peptides.map { path -> [path] }
        }
    }
    PREPARE_PEPTIDES(channel.value(samplesheet.collect { row -> row[0].id.toString() }), runtime, peptides)
    GAPMS(runtime, PREPARE_PEPTIDES.out.peptides, annotations, assembly, bam)
    softwareVersionsToYAML(channel.topic('versions'))
        .collectFile(storeDir: "${params.outdir}/pipeline_info", name: 'gapms_software_versions.yml', sort: true, newLine: true)
    emit:
    results = GAPMS.out.results
    versions = GAPMS.out.versions
}
