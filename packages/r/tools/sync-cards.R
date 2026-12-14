#!/usr/bin/env Rscript
args <- commandArgs(trailingOnly = TRUE)
root <- normalizePath(if (length(args)) args[1] else ".")
paths <- sort(list.files(file.path(root, "rules"),
  pattern = "^card[.]yaml$",
  full.names = TRUE, recursive = TRUE
), method = "radix")
ids <- vapply(paths, function(path) jsonlite::fromJSON(path, simplifyVector = FALSE)$id, "")
if (!length(ids) || anyDuplicated(ids)) stop("catalog ids must be unique")
directory <- file.path(root, "packages/r/inst/cards")
dir.create(directory, recursive = TRUE, showWarnings = FALSE)
expected <- paste0(ids, ".json")
existing <- list.files(directory, pattern = "[.]json$")
if ("--check" %in% args && !setequal(existing, expected)) stop("packaged catalog set differs from source")
for (i in seq_along(ids)) {
  from <- paths[i]
  to <- file.path(directory, expected[i])
  if ("--check" %in% args) {
    if (!file.exists(to) || !identical(
      readBin(from, "raw", file.info(from)$size),
      readBin(to, "raw", file.info(to)$size)
    )) {
      stop(paste("stale packaged card", ids[i]))
    }
  } else if (!file.copy(from, to, overwrite = TRUE)) stop("card copy failed")
}
if (!"--check" %in% args) unlink(file.path(directory, setdiff(existing, expected)))
cat(sprintf("%d packaged catalog cards match source bytes\n", length(ids)))

source(file.path(root, "packages/r/R/provenance.R"))
manifest <- .oba_source_manifest(root)
path <- file.path(root, "packages/r/inst/source-manifest.json")
if ("--check" %in% args) {
  if (!file.exists(path) || !identical(jsonlite::fromJSON(path, simplifyVector = FALSE), manifest)) {
    stop("stale R source manifest; regenerate before package build")
  }
} else {
  jsonlite::write_json(manifest, path, auto_unbox = TRUE, pretty = TRUE)
}
cat("R source/card/helper manifest checked\n")
