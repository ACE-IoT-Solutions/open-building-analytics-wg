#!/usr/bin/env Rscript
# Genuine installed CLI first-error priority; no namespace mocking or product hooks.
args <- commandArgs(TRUE)
option <- function(name) {
  i <- match(name, args)
  if (is.na(i) || i == length(args)) stop(paste("required option", name))
  args[i + 1L]
}
root <- normalizePath(option("--root"), mustWork = TRUE)
phase <- option("--phase")
out <- option("--out")
if (!phase %in% c("staged", "admitted") || file.exists(out)) stop("invalid phase or existing receipt")
namespace <- asNamespace("openbuildinganalytics")
lookup <- function(name) get(name, envir = namespace, inherits = FALSE)
lookup(".oba_source_assert_cli")(root, "packages/r/tools/check-apar-priority.R")
admitted <- lookup(".oba_r_admitted")(lookup("oba_describe")("apar.r01"))
if (admitted != (phase == "admitted")) stop("installed card availability differs from selected proof phase")
controls <- lookup(".oba_apar_read_json")(file.path(root,
  "docs/evidence/apar-r-native-20261216/transport-guard-controls.json"))$controls
folder <- dirname(out)
malformed <- file.path(folder, paste0("priority-", phase, "-malformed.json"))
writeLines("[broken", malformed, useBytes = TRUE)
results <- list()
for (case in controls) {
  if (is.null(case$admitted) || case$admitted != admitted) next
  log <- file.path(folder, paste0(case$id, ".log"))
  if (file.exists(log)) stop("refusing to replace a first priority log")
  cli <- file.path(root, "packages/r/conformance/evaluate.R")
  output <- file.path(folder, paste0(case$id, "-unexpected-output.json"))
  invocation <- c(cli, "--root", root, "--rule", "apar.r01",
    "--apar-binding", file.path(folder, "missing-binding.json"), "--input",
    file.path(folder, "missing-input.csv"), "--out", output)
  if (!is.null(case$paramsText)) invocation <- c(invocation, "--params", malformed)
  if (isTRUE(case$streaming)) invocation <- c(invocation, "--streaming")
  status <- system2(file.path(R.home("bin"), "Rscript"), vapply(invocation, shQuote, ""),
    stdout = log, stderr = log)
  text <- paste(readLines(log, warn = FALSE), collapse = "\n")
  if (status == 0L || !grepl(case$expectedCode, text, fixed = TRUE) || file.exists(output)) {
    stop(paste("first priority mismatch; original log preserved", log))
  }
  results[[length(results) + 1L]] <- list(id = case$id, status = status,
    expectedFirstCode = case$expectedCode, log = log)
}
lookup(".oba_source_assert_cli")(root, "packages/r/tools/check-apar-priority.R")
receipt <- list(status = "pass", phase = phase, cases = results,
  limit = "Actual CLI error priority plus source ordering; no OS file-open trace or numerical execution claim.")
writeLines(lookup(".oba_apar_json")(receipt), out, useBytes = TRUE)
