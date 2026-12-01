process NCBI_TAXONOMY {
    conda "${moduleDir}/environment.yml"
    label 'process_single'
    input:
    val taxid
    output:
    path 'taxonomy.txt', emit: taxonomy
    path 'versions.yml', emit: versions, topic: versions
    script:
    if (!(taxid.toString() ==~ /[1-9][0-9]*/)) error '--taxID must be a positive numeric NCBI taxonomy ID'
    """
    python3 - <<'PY'
    import json, urllib.request
    taxid = '${taxid}'
    url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=taxonomy&id='+taxid+'&retmode=json'
    with urllib.request.urlopen(url,timeout=60) as response:
        name = json.load(response)['result'][taxid]['scientificname']
    if len(name.split()) < 2: raise ValueError('VARUS needs a species-level taxon')
    from pathlib import Path
    Path('taxonomy.txt').write_text(name+'\\n')
    PY
    tool_versions.py --process NCBI_TAXONOMY --tool python3 --output versions.yml
    """

    stub:
    """
    printf 'Daucus carota\n' > taxonomy.txt
    printf '{"NCBI_TAXONOMY":{"python3":"stub"}}\n' > versions.yml
    """
}
