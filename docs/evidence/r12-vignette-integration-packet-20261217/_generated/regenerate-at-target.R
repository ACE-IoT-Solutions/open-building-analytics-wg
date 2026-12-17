# FUTURE ROOT-OWNED GENERATED METADATA STEP, not executed by this packet.
a <- commandArgs(trailingOnly = TRUE)
stopifnot(length(a) == 1L)
root <- normalizePath(a[1], mustWork = TRUE)
source(file.path(root, "packages/r/R/provenance.R"))
manifest <- .oba_source_manifest(root)
stopifnot(length(manifest$functions) == 544L)
jsonlite::write_json(manifest, file.path(root, "packages/r/inst/source-manifest.json"),
                    auto_unbox = TRUE, pretty = TRUE)
