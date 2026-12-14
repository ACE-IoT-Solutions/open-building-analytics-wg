#!/usr/bin/env Rscript
# Observed public CLI checks against existing frozen expectations, never oracle generation.
args <- commandArgs(TRUE)
root <- normalizePath(args[1], mustWork = TRUE)
namespace <- asNamespace("openbuildinganalytics")
lookup <- function(name) base::get(name, envir = namespace, inherits = FALSE)
lookup(".oba_source_assert_cli")(root, "packages/r/tools/check-source-public.R")
context <- tempfile("oba-public-cli-")
dir.create(context)
on.exit_cleanup <- function() unlink(context, recursive = TRUE)
helper <- file.path(root, "packages/r/conformance/evaluate.R")
load <- function(path) jsonlite::fromJSON(path, simplifyVector = FALSE)
results <- list()
call <- function(id, extra, success = TRUE) {
  output <- file.path(context, paste0(id, ".json"))
  writeLines("stale", output)
  log <- file.path(context, paste0(id, ".log"))
  status <- system2(file.path(R.home("bin"), "Rscript"),
    c(shQuote(helper), "--root", shQuote(root), "--out", shQuote(output), extra),
    stdout = log, stderr = log
  )
  valid <- if (success) status == 0 && file.exists(output) else status != 0 && !file.exists(output)
  if (!valid) stop(paste("public CLI failed", id, paste(readLines(log), collapse = " ")))
  results[[id]] <<- list(pass = TRUE, exit = status)
  if (success) load(output) else NULL
}
for (name in c(
  "fc1/fault", "fc1/empty", "fc1/microsecond-intervals",
  "fc1/running-floor-below", "fc4/fault", "fc4/mode-prefix-unknown"
)) {
  parts <- strsplit(name, "/", fixed = TRUE)[[1]]
  folder <- file.path(root, "rules/openfdd", parts[1], "vectors", parts[2])
  case <- load(file.path(folder, "case.json"))
  expected <- load(file.path(folder, "expected.json"))
  params <- case$params
  if (!is.null(case$pollSeconds)) params$pollSeconds <- case$pollSeconds
  params_path <- file.path(context, "params.json")
  jsonlite::write_json(params, params_path, auto_unbox = TRUE, digits = I(17))
  options <- c(
    "--rule", paste0("openfdd.", parts[1]), "--input", shQuote(file.path(folder, "input.csv")),
    "--params", shQuote(params_path)
  )
  for (capture in c(FALSE, TRUE)) {
    actual <- call(
      paste0(gsub("/", "-", name), "-", capture),
      c(options, if (capture) "--diagnostics")
    )
    for (field in names(expected)) {
      if (field == "summary") {
        for (key in names(expected$summary)) {
          a <- actual$summary[[key]]
          b <- expected$summary[[key]]
          equal <- if (grepl("Seconds$", key)) identical(as.double(a), as.double(b)) else identical(a, b)
          if (!equal) stop(paste(name, field, key, "differs"))
        }
      } else if (!identical(actual[[field]], expected[[field]])) {
        stop(paste(name, field, "differs"))
      }
    }
    if (capture) stopifnot(identical(actual$sourceExecution$version, "oba-source-execution-v1"))
    if (parts[2] == "empty") stopifnot("sourceSummary" %in% names(actual), is.null(actual$sourceSummary))
  }
}
input <- file.path(root, "rules/openfdd/fc1/vectors/fault/input.csv")
call("streaming-refused", c("--rule", "openfdd.fc1", "--input", shQuote(input), "--streaming"), FALSE)
params_path <- file.path(context, "boolean.json")
writeLines('{"pressureError":true}', params_path)
call("boolean-override-refused", c(
  "--rule", "openfdd.fc1", "--input", shQuote(input),
  "--params", shQuote(params_path)
), FALSE)
# Exercise real public calls with staged/absent installed capability metadata.
card_path <- system.file("cards", "openfdd.fc1.json", package = "openbuildinganalytics")
original <- readBin(card_path, "raw", file.info(card_path)$size)
local({
  on.exit(writeBin(original, card_path))
  for (capability in list(NULL, list(status = "not_implemented"))) {
    card <- jsonlite::fromJSON(rawToChar(original), simplifyVector = FALSE)
    card$implementations$rust$status <- "verified"
    card$implementations$r <- capability
    jsonlite::write_json(card, card_path, auto_unbox = TRUE, digits = I(17))
    for (name in c("oba_run", "oba_run_with_diagnostics")) {
      error <- tryCatch(
        lookup(name)("openfdd.fc1", NULL, list(pressureError = TRUE), streaming = TRUE),
        oba_not_implemented = identity
      )
      stopifnot(inherits(error, "oba_not_implemented"))
    }
  }
})
local({
  on.exit(writeBin(original, card_path))
  card <- jsonlite::fromJSON(rawToChar(original), simplifyVector = FALSE)
  card$implementations$r$status <- "verified"
  jsonlite::write_json(card, card_path, auto_unbox = TRUE, digits = I(17))
  data <- lookup(".oba_source_csv")(file.path(root, "rules/openfdd/fc1/vectors/empty/input.csv"))
  expected <- load(file.path(root, "rules/openfdd/fc1/vectors/empty/expected.json"))
  for (name in c("oba_run", "oba_run_with_diagnostics")) {
    actual <- lookup(".oba_source_public_fields")(lookup(name)("openfdd.fc1", data))
    for (field in names(expected)) {
      if (field == "summary") {
        for (key in names(expected$summary)) {
          a <- actual$summary[[key]]
          b <- expected$summary[[key]]
          stopifnot(if (grepl("Seconds$", key)) identical(as.double(a), as.double(b)) else identical(a, b))
        }
      } else {
        stopifnot(identical(actual[[field]], expected[[field]]))
      }
    }
  }
})
results$verified_capability_admitted <- list(pass = TRUE, publicCalls = 2)
stopifnot(identical(readBin(card_path, "raw", file.info(card_path)$size), original))
results$absent_capability_before_bad_input <- list(pass = TRUE, publicCalls = 4)
lookup(".oba_source_assert_cli")(root, "packages/r/tools/check-source-public.R")
jsonlite::write_json(results, file.path(root, "source-public-cli.json"), auto_unbox = TRUE)
cat("Public installed CLI: ", length(results), "/", length(results), "\n", sep = "")
on.exit_cleanup()
