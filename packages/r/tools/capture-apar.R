#!/usr/bin/env Rscript
# Installed transport capture only. Expected values are never computed here.
args <- commandArgs(TRUE)
option <- function(name) {
  i <- match(name, args)
  if (is.na(i) || i == length(args)) stop(paste("required option", name))
  args[i + 1L]
}
root <- normalizePath(option("--root"), mustWork = TRUE)
out <- option("--out")
namespace <- asNamespace("openbuildinganalytics")
lookup <- function(name) get(name, envir = namespace, inherits = FALSE)
lookup(".oba_source_assert_cli")(root, "packages/r/tools/capture-apar.R")
if (file.exists(out)) unlink(out)
captures <- list()
load <- function(path) lookup(".oba_apar_read_json")(path)
paths <- sort(list.files(file.path(root, "rules/apar"), pattern = "^case.json$",
  recursive = TRUE, full.names = TRUE), method = "radix")
identities <- character()
for (path in paths) {
  case <- load(path)
  folder <- dirname(path)
  rule <- basename(dirname(dirname(folder)))
  id <- paste0("apar.", rule)
  identity <- paste(id, case$id, sep = "/")
  if (identity %in% identities) stop("duplicate APAR capture identity")
  identities <- c(identities, identity)
  contract <- lookup(".oba_apar_contract")(id, case$params)
  lookup(".oba_apar_binding")(case$aparBinding, contract)
  input <- lookup(".oba_apar_csv")(file.path(folder, "input.csv"))
  # Direct installed entrypoint receives admitted numeric clocks, not text coercion.
  shaped <- lookup(".oba_apar_input_shape")(input, case$aparBinding, contract$description)
  shaped$timestamps <- lookup(".oba_apar_clock_transport")(shaped$timestamps)
  actual <- lookup("oba_run_apar")(id, shaped, case$aparBinding, case$params)
  captures[[length(captures) + 1L]] <- list(ruleId = id, caseId = case$id,
    output = lookup(".oba_apar_wire_fields")(actual))
}
if (length(captures) != 351L) stop("APAR capture requires all351 frozen identities")
lookup(".oba_source_assert_cli")(root, "packages/r/tools/capture-apar.R")
writeLines(lookup(".oba_apar_json")(captures), out, useBytes = TRUE)
