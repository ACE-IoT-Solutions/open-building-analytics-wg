#!/usr/bin/env Rscript
# Installed public lexical API only. Requests/expectations are independently frozen.
args <- commandArgs(TRUE)
option <- function(name) {
  index <- match(name, args)
  if (is.na(index) || index == length(args)) stop(paste("missing", name))
  args[index + 1L]
}
root <- normalizePath(option("--root"), mustWork = TRUE)
requests <- option("--requests")
out <- option("--out")
sidecar <- paste0(out, ".actuals.jsonl")
if (file.exists(out) || file.exists(sidecar)) stop("refusing an existing VPACC capture or sidecar")
namespace <- asNamespace("openbuildinganalytics")
lookup <- function(name) base::get(name, envir = namespace, inherits = FALSE)
lookup(".oba_assert_package")(root)
lines <- readLines(requests, warn = FALSE, encoding = "UTF-8")
if (!length(lines)) stop("empty frozen VPACC request set")
json <- function(value) lookup(".oba_vp_json_write")(value, TRUE)
keys <- character()
records <- list()
actuals <- file(sidecar, open = "wx", encoding = "UTF-8")
tryCatch({
  for (i in seq_along(lines)) {
    record <- lookup(".oba_vp_json_parse")(lines[i])
    id <- record[["ruleId", exact = TRUE]]
    case <- record[["caseId", exact = TRUE]]
    if (!lookup(".oba_vp_string")(case)) stop("capture caseId must be a raw string")
    identity <- paste(id, case, sep = "/")
    if (identity %in% keys) stop("duplicate frozen request identity")
    keys <- c(keys, identity)
    # Public availability and fixed selector own admission; do not fabricate tokens.
    response <- lookup("oba_run_vpacc_json")(id, json(record[["request", exact = TRUE]]))
    body <- paste0('{"ruleId":', json(id), ',"caseId":', json(case), ',"actual":', response, "}")
    writeLines(body, actuals, useBytes = TRUE)
    flush(actuals)
    records[[i]] <- body
  }
  lookup(".oba_assert_package")(root)
  final <- file(out, open = "wx", encoding = "UTF-8")
  tryCatch(writeLines(paste0("[", paste0(unlist(records), collapse = ","), "]"), final, useBytes = TRUE),
           finally = close(final))
}, finally = close(actuals))
