import java.nio.file.Files

class PipelineInputs {
    static Map identity(java.nio.file.Path path) {
        def digest = java.security.MessageDigest.getInstance('SHA-256')
        Files.newInputStream(path).withCloseable { input ->
            byte[] buffer = new byte[1024*1024]
            int count
            while ((count = input.read(buffer)) != -1) digest.update(buffer, 0, count)
        }
        return [path:path.toString(), bytes:Files.size(path), sha256:digest.digest().encodeHex().toString()]
    }
    static String quote(Object value) {
        return "'" + value.toString().replace("'", "'\"'\"'") + "'"
    }
    static List values(Object value) {
        if (value == null || value == false || value == '') return []
        return value instanceof Collection ? value.flatten() : [value]
    }
    static void validate(Map p, Set allowed) {
        def unknown = p.keySet().findAll { !allowed.contains(it) }
        if (unknown) throw new IllegalArgumentException("Unknown pipeline parameter(s): ${unknown.join(', ')}; see --help and docs/usage.md")
        for (key in ['help','version','non_tryptic','rescue_one_edit','keep_work','add_contaminants']) {
            if (!(p[key] instanceof Boolean)) throw new IllegalArgumentException("--${key} must be true or false")
        }
        if (!(p.peptide_score.toString().isDouble()) || !Double.isFinite(p.peptide_score.toString().toDouble()) || p.peptide_score.toString().toDouble() < 0 || p.peptide_score.toString().toDouble() > 1)
            throw new IllegalArgumentException('--peptide_score must be between 0 and 1')
        if (!(p.decoy_tag.toString() ==~ /[A-Za-z0-9_]+/)) throw new IllegalArgumentException('--decoy_tag must contain letters, numbers or underscores')
        if (!p.outdir || !p.outdir.toString().trim()) throw new IllegalArgumentException('--outdir must be a nonempty directory path')
        if (!(p.publish_dir_mode in ['copy','copyNoFollow','symlink','rellink','link'])) throw new IllegalArgumentException('--publish_dir_mode must be copy, copyNoFollow, symlink, rellink or link')
        if (!(p.fasta ?: p.genome_fasta)) throw new IllegalArgumentException('--fasta (or --genome_fasta) is required')
        if (p.fasta && p.genome_fasta) throw new IllegalArgumentException('Choose --fasta or --genome_fasta, not both')
        if (p.input && p.peptides) throw new IllegalArgumentException('Choose --input or --peptides, not both')
        if (p.input && p.peptide_identification != 'provided') throw new IllegalArgumentException('--input is for supplied peptides; leave --peptide_identification provided')
        if (!(p.genome_option.toString().toLowerCase() in ['none','helixer','tiberius']))
            throw new IllegalArgumentException('--genome_option must be none, helixer, or tiberius')
        if (!(p.rna_library in ['unstranded','firststrand','secondstrand']))
            throw new IllegalArgumentException('--rna_library must be unstranded, firststrand, or secondstrand')
        for (key in ['threads','min_length','genetic_code','varus_max_batches']) {
            if (!(p[key].toString() ==~ /[1-9][0-9]*/))
                throw new IllegalArgumentException("--${key} must be a positive integer")
        }
        if (!(p.max_peptide_qvalue.toString().isDouble()) || !Double.isFinite(p.max_peptide_qvalue.toString().toDouble()) || p.max_peptide_qvalue.toString().toDouble() < 0 || p.max_peptide_qvalue.toString().toDouble() > 1)
            throw new IllegalArgumentException('--max_peptide_qvalue must be between 0 and 1')
        if (p.peptide_identification in ['casanovo','fragpipe'] && p.peptide_column) throw new IllegalArgumentException('--peptide_column is only for supplied --peptides')
        if (p.taxID && p.rna_seq_bam) throw new IllegalArgumentException('Choose --taxID or --rna_seq_bam, not both')
        if (p.bam_index && !p.rna_seq_bam) throw new IllegalArgumentException('--bam_index requires --rna_seq_bam')
        if (p.prediction_gff_file && p.genome_option.toString().toLowerCase() != 'none')
            throw new IllegalArgumentException('--prediction_gff_file replaces prediction; leave --genome_option none')
        if (p.genome_option.toString().toLowerCase() == 'helixer' && !p.lineage_helixer)
            throw new IllegalArgumentException('--lineage_helixer is required for Helixer')
        if (p.genome_option.toString().toLowerCase() == 'tiberius' && !p.model_cfg_tiberius)
            throw new IllegalArgumentException('--model_cfg_tiberius is required for Tiberius')
    }
}
