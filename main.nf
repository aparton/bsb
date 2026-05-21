#!/usr/bin/env nextflow

nextflow.enable.dsl = 2


process FILTER_BED {
    tag "$sample_id"

    input:
    tuple val(sample_id), path(bed)

    output:
    tuple val(sample_id), path("${sample_id}.filtered.bed")

    script:
    """
    filter_bed.py \\
        --input  ${bed} \\
        --output ${sample_id}.filtered.bed \\
        --min-mapq ${params.min_mapq}
    """
}


process INTERSECT {
    tag "$sample_id"

    input:
    tuple val(sample_id), path(filtered_bed)
    path  asisi_sites

    output:
    tuple val(sample_id), path(filtered_bed), path("${sample_id}.asisi.bed")

    script:
    """
    bedtools intersect \\
        -a ${filtered_bed} \\
        -b ${asisi_sites} \\
        -wa -wb \\
        > ${sample_id}.asisi.bed
    """
}


process NORMALISE {
    tag "$sample_id"

    input:
    tuple val(sample_id), path(filtered_bed), path(intersected_bed)
    path  asisi_sites

    output:
    path "${sample_id}.norm.tsv"

    script:
    """
    normalise.py \\
        --sample      ${sample_id} \\
        --filtered    ${filtered_bed} \\
        --intersected ${intersected_bed} \\
        --asisi-sites ${asisi_sites} \\
        --output      ${sample_id}.norm.tsv
    """
}


process COLLECT {
    tag "combine"

    input:
    path per_sample_tsvs

    output:
    path "combined.tsv"

    script:
    """
    set -euo pipefail
    first=\$(ls *.norm.tsv | sort | head -n 1)
    head -n 1 "\$first" > combined.tsv
    for f in \$(ls *.norm.tsv | sort -V); do
        tail -n +2 "\$f" >> combined.tsv
    done
    """
}


// =========================================================================
// Workflow
// =========================================================================

workflow {

    samples_ch = Channel
        .fromPath("${params.breaks_dir}/*.breakends.bed", checkIfExists: true)
        .map { f -> tuple(f.simpleName.replaceFirst(/\.breakends$/, ''), f) }

    asisi_ch = file(params.asisi_sites, checkIfExists: true)

    filtered_ch    = FILTER_BED(samples_ch)
    intersected_ch = INTERSECT(filtered_ch, asisi_ch)
    per_sample_ch  = NORMALISE(intersected_ch, asisi_ch)

    COLLECT(per_sample_ch.collect())
}
