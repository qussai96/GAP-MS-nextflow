#!/usr/bin/env nextflow
// Uses the nf-core pipeline template; external development pending community adoption.
include { GAP_FLOW as GAPMS } from './workflows/gap_flow'
include { PIPELINE_INITIALISATION; PIPELINE_COMPLETION } from './subworkflows/local/utils_nfcore_gapms_pipeline'

workflow QUSSAI96_GAPMS {
    main:
    GAPMS()
}

workflow {
    main:
    PIPELINE_INITIALISATION(
        params.version, params.validate_params, params.monochrome_logs, args,
        params.outdir, params.input, params.help, params.help_full, params.show_hidden
    )
    QUSSAI96_GAPMS()
    PIPELINE_COMPLETION(
        params.email, params.email_on_fail, params.plaintext_email,
        params.outdir, params.monochrome_logs
    )
}
