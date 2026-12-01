include { NCBI_TAXONOMY } from '../../../modules/local/ncbi/taxonomy'
include { VARUS } from '../../../modules/local/varus'
workflow VARUS_WORKFLOW {
    take:
    assembly
    main:
    NCBI_TAXONOMY(params.taxID)
    VARUS(assembly, NCBI_TAXONOMY.out.taxonomy)
    emit:
    bam = VARUS.out.bam
}
