#!/usr/bin/env Rscript
args <- commandArgs(trailingOnly = TRUE)
root <- normalizePath(if (length(args)) args[1] else ".")
ids <- c(sprintf("g36.mzvav.fc%02d", 1:15), "oba.sensor.flatline")
folders <- c(sprintf("g36.mzvav/fc%02d", 1:15), "oba/sensor-flatline")
for (i in seq_along(ids)) {
  from <- file.path(root, "rules", folders[i], "card.yaml")
  to <- file.path(root, "packages/r/inst/cards", paste0(ids[i], ".json"))
  if ("--check" %in% args) {
    if (!file.exists(to) || !identical(
      readBin(from, "raw", file.info(from)$size),
      readBin(to, "raw", file.info(to)$size)
    )) {
      stop(paste("stale packaged card", ids[i]))
    }
  } else {
    if (!file.copy(from, to, overwrite = TRUE)) stop("card copy failed")
  }
}
cat("Sixteen packaged cards match source bytes\n")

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
