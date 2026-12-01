process THERMORAWFILEPARSER {
    label 'process_low'
    input:
    tuple val(meta), path(raw)
    output:
    tuple val(meta), path('converted.mzML'), emit: spectra
    path 'versions.yml', emit: versions, topic: versions
    script:
    """
    ThermoRawFileParser.sh -i ${PipelineInputs.quote(raw)} -b converted.mzML -f 1
    tool_versions.py --process THERMORAWFILEPARSER --tool ThermoRawFileParser.sh --output versions.yml
    """

    stub:
    """
    touch converted.mzML
    printf '{"THERMORAWFILEPARSER":{"ThermoRawFileParser.sh":"stub"}}\n' > versions.yml
    """
}
