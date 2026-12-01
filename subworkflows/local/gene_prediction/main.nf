include { TIBERIUS } from '../../../modules/local/tiberius'
include { HELIXER } from '../../../modules/local/helixer'
workflow GENE_PREDICTION {
    take:
    assembly
    main:
    if (params.genome_option.toString().equalsIgnoreCase('helixer')) {
        HELIXER(assembly)
        result = HELIXER.out.annotation
    } else {
        def modelName = params.model_cfg_tiberius.toString()
        def candidate = file(modelName)
        def modelFile = candidate.isFile() ? [candidate] : []
        if (!modelFile && (modelName.contains('/') || modelName.contains('\\'))) error 'Tiberius model configuration file does not exist'
        TIBERIUS(assembly, channel.value(modelFile))
        result = TIBERIUS.out.annotation
    }
    emit:
    annotation = result
}
