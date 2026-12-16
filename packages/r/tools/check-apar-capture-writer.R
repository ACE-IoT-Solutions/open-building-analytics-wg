#!/usr/bin/env Rscript
# Evidence I/O utility controls. No FDD evaluator is invoked.
args <- commandArgs(TRUE)
option <- function(name) {
  i <- match(name, args)
  if (is.na(i) || i == length(args)) stop(paste("required option", name))
  args[i + 1L]
}
root <- normalizePath(option("--root"), mustWork = TRUE)
out <- option("--out")
if (file.exists(out)) stop("refusing to replace a writer-control receipt")
namespace <- asNamespace("openbuildinganalytics")
lookup <- function(name) get(name, envir = namespace, inherits = FALSE)
lookup(".oba_source_assert_cli")(root, "packages/r/tools/check-apar-capture-writer.R")
source(file.path(root, "packages/r/tools/apar-capture-writer.R"))
source(file.path(root, "packages/r/tools/apar-control-helpers.R"))
controls <- lookup(".oba_apar_read_json")(file.path(root,
  "docs/evidence/apar-r-native-20261216/output-preservation-controls.json"))$controls
serialize <- lookup(".oba_apar_json")
results <- list()
for (case in controls) {
  if (!identical(case$surface, "capture")) next
  path <- file.path(dirname(out), paste0(case$id, ".json"))
  sidecar <- paste0(path, ".cases.jsonl")
  reservation <- paste0(path, ".capture")
  if (any(vapply(c(path, sidecar, reservation), apar_capture_exists, FALSE))) {
    stop("preserving existing writer-control artifacts")
  }
  if (!is.null(case$priorOutput)) writeBin(charToRaw(case$priorOutput), path)
  if (!is.null(case$priorSidecar)) writeBin(charToRaw(case$priorSidecar), sidecar)
  if (isTRUE(case$priorReservation)) {
    if (!dir.create(reservation)) stop("cannot create prior reservation fixture")
    writeBin(charToRaw("prior-reservation\n"), file.path(reservation, "marker"))
  }
  if (isTRUE(case$expectedRefusal)) {
    error <- tryCatch(apar_capture_open(path), error = identity)
    if (!inherits(error, "error")) stop("existing capture was not refused")
  } else {
    run <- function() {
      writer <- apar_capture_open(path)
      on.exit(try(close(writer$stream), silent = TRUE), add = TRUE)
      if (isTRUE(case$injectLaterError)) {
        apar_capture_append(writer, case$utilityRecord, serialize)
        stop("injected later writer utility failure")
      }
      for (record in case$utilityRecords) apar_capture_append(writer, record, serialize)
      close(writer$stream)
      on.exit(NULL)
      apar_capture_finish(writer, case$utilityRecords, serialize)
    }
    if (isTRUE(case$injectLaterError)) {
      error <- tryCatch(run(), error = identity)
      if (!inherits(error, "error") ||
          !grepl("injected later writer utility failure", conditionMessage(error), fixed = TRUE)) {
        stop("did not preserve the intended later utility failure")
      }
    } else run()
  }
  if (isTRUE(case$expectedOutputUnchanged)) {
    stopifnot(identical(readBin(path, "raw", n = file.info(path)$size), charToRaw(case$priorOutput)))
  }
  if (isTRUE(case$expectedSidecarUnchanged)) {
    stopifnot(identical(readBin(sidecar, "raw", n = file.info(sidecar)$size), charToRaw(case$priorSidecar)))
  }
  if (isTRUE(case$priorReservation)) {
    marker <- file.path(reservation, "marker")
    stopifnot(identical(readBin(marker, "raw", n = file.info(marker)$size), charToRaw("prior-reservation\n")))
  }
  if (!is.null(case$expectedSidecar)) {
    stopifnot(identical(readBin(sidecar, "raw", n = file.info(sidecar)$size), charToRaw(case$expectedSidecar)))
  }
  if (isTRUE(case$expectedFinalAbsent)) stopifnot(!file.exists(path))
  if (!is.null(case$expectedCompletedJson)) {
    apar_control_equal(lookup(".oba_apar_read_json")(path), case$expectedCompletedJson, case$id)
  }
  results[[length(results) + 1L]] <- list(id = case$id, pass = TRUE)
}
lookup(".oba_source_assert_cli")(root, "packages/r/tools/check-apar-capture-writer.R")
writeLines(serialize(list(status = "pass", scope = "writer utility only; no scientific API invoked",
  controls = results, artifactDirectory = dirname(out))), out, useBytes = TRUE)
