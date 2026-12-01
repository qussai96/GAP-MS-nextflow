include { THERMORAWFILEPARSER } from '../../../modules/local/thermorawfileparser'
include { CASANOVO } from '../../../modules/local/casanovo'
include { MZTAB_CONVERT } from '../../../modules/local/mztab/convert'
workflow CASANOVO_WORKFLOW {
    main:
    if (params.mzTab_casanovo) {
        mztab = channel.fromPath(params.mzTab_casanovo, checkIfExists: true).toList()
    } else {
        if (!params.raw_ms_files) error 'Casanovo requires --raw_ms_files (mzML or MGF glob) or --mzTab_casanovo'
        raw = channel.fromPath(params.raw_ms_files, checkIfExists: true).map { path ->
            if (!(path.name.toLowerCase() ==~ /.*\.(raw|mzml|mgf)(\.gz)?/))
                error 'Casanovo requires Thermo RAW, mzML, or MGF spectra'
            tuple([id: path.name.replaceAll(/[^a-zA-Z0-9._-]/,'_')], path)
        }
        branches = raw.branch {
            vendor: it[1].name.toLowerCase().endsWith('.raw')
            open: true
        }
        THERMORAWFILEPARSER(branches.vendor)
        CASANOVO(branches.open.mix(THERMORAWFILEPARSER.out.spectra))
        mztab = CASANOVO.out.mztab.toList()
    }
    MZTAB_CONVERT(mztab)
    emit:
    peptides = MZTAB_CONVERT.out.peptides
}
