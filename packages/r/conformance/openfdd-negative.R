#!/usr/bin/env Rscript
args <- commandArgs(TRUE)
root <- normalizePath(if (length(args)) args[1] else "/oba")
namespace <- asNamespace("openbuildinganalytics")
base::get(".oba_source_assert_cli", namespace, inherits = FALSE)(root,
  "packages/r/conformance/openfdd-negative.R")
context <- tempfile("oba-source-negative-")
dir.create(context)
copy_tree <- function(from, to) {
  dir.create(to, recursive = TRUE, showWarnings = FALSE)
  files <- list.files(from, all.files = TRUE, no.. = TRUE, full.names = TRUE)
  stopifnot(all(file.copy(files, to, recursive = TRUE)))
}
copy <- file.path(context, "root")
for (folder in c("packages/r", "rules")) copy_tree(file.path(root, folder), file.path(copy, folder))
helper <- file.path(root, "packages/r/conformance/openfdd-profile.R")
results <- list()
run <- function(id, selected = copy, script = helper, pattern = "openfdd.fc1", expected = 1,
                report_expected = FALSE, environment = character()) {
  output <- file.path(context, paste0(id, ".json"))
  log <- file.path(context, paste0(id, ".log"))
  status <- system2(file.path(R.home("bin"), "Rscript"),
    c(shQuote(script), "--root", shQuote(selected), "--out", shQuote(output), "--rules", shQuote(pattern)),
    stdout = log, stderr = log, env = environment
  )
  correct <- if (expected == 0) status == 0 else status != 0
  correct <- correct && identical(file.exists(output), report_expected)
  results[[id]] <<- list(pass = correct, exit = status, reportWritten = file.exists(output))
  if (!correct) stop(paste("negative contract failed", id))
}
run("unknown-selector", pattern = "missing.*")
# Actual installed package compared with a changed selected runtime source.
path <- file.path(copy, "packages/r/R/openfdd_profile_engine.R")
bytes <- readBin(path, "raw", file.info(path)$size)
writeBin(c(bytes, charToRaw("\n# changed selected source\n")), path)
run("changed-runtime")
writeBin(bytes, path)
# Executing helper bytes must match, even when the selected root and installed package agree.
script <- file.path(context, "altered-helper.R")
file.copy(helper, script)
cat("\n# changed executing helper\n", file = script, append = TRUE)
run("changed-executing-helper", script = script)
# Metadata not present in the old canonical manifest still has its own immutable hash guard.
path <- file.path(copy, "packages/r/inst/openfdd-profile/bindings.json")
bytes <- readBin(path, "raw", file.info(path)$size)
writeBin(c(bytes, charToRaw("\n")), path)
run("changed-source-binding")
writeBin(bytes, path)
path <- file.path(copy, "rules/openfdd/fc1/card.yaml")
bytes <- readBin(path, "raw", file.info(path)$size)
card <- jsonlite::fromJSON(path, simplifyVector = FALSE)
card$roles$required[[1]]$unit <- "kPa"
jsonlite::write_json(card, path, auto_unbox = TRUE)
run("changed-card-unit")
writeBin(bytes, path)
folder <- file.path(copy, "rules/openfdd/fc1/vectors")
copy_tree(file.path(folder, "fault"), file.path(folder, "duplicate-fault"))
run("duplicate-case")
unlink(file.path(folder, "duplicate-fault"), recursive = TRUE)
path <- file.path(folder, "fault/expected.json")
bytes <- readBin(path, "raw", file.info(path)$size)
expected <- jsonlite::fromJSON(path, simplifyVector = FALSE)
expected$raw[[1]] <- !expected$raw[[1]]
jsonlite::write_json(expected, path, auto_unbox = TRUE)
run("wrong-expected-red", report_expected = TRUE)
writeBin(bytes, path)
# Loaded startup shadows must never replace the namespace-bound entrypoint.
profile <- file.path(context, "profile.R")
marker <- file.path(context, "profile-loaded")
sentinel <- file.path(context, "shadow-called")
writeLines(c(
  paste0("writeLines('loaded',", dQuote(marker, FALSE), ")"),
  paste0(".oba_source_run <- function(...) {writeLines('shadow',", dQuote(sentinel, FALSE), ");stop('shadow')}")
), profile)
run("loaded-shadow-positive",
  expected = 0, report_expected = TRUE,
  environment = paste0("R_PROFILE_USER=", profile)
)
stopifnot(file.exists(marker), !file.exists(sentinel))
base::get(".oba_source_assert_cli", namespace, inherits = FALSE)(root,
  "packages/r/conformance/openfdd-negative.R")
jsonlite::write_json(results, file.path(root, "source-negative.json"), auto_unbox = TRUE)
cat("Native R source CLI contracts: ", length(results), "/", length(results), "\n", sep = "")
unlink(context, recursive = TRUE)
