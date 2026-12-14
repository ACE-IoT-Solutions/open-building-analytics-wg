#!/usr/bin/env Rscript
suppressPackageStartupMessages(library(openbuildinganalytics))
root <- normalizePath(commandArgs(TRUE)[1], mustWork = TRUE)
read_json <- function(path) jsonlite::fromJSON(path, simplifyVector = FALSE)
read_inputs <- function(path) {
  frame <- read.csv(path, check.names = FALSE, colClasses = "character", na.strings = "")
  text <- frame$timestamp_utc
  times <- as.numeric(as.POSIXct(sub("Z$", "+0000", sub("[+]00:00$", "+0000", text)),
    format = "%Y-%m-%dT%H:%M:%OS%z", tz = "UTC"
  ))
  times[is.na(text) | !grepl("(Z|[+]00:00)$", text)] <- NA_real_
  columns <- lapply(frame[names(frame) != "timestamp_utc"], function(x) {
    values <- suppressWarnings(as.numeric(x))
    values[!is.finite(values)] <- NA_real_
    values
  })
  list(timestamps = times, columns = columns)
}
sort_keys <- function(x) {
  if (!is.list(x)) {
    return(x)
  }
  if (!is.null(names(x))) x <- x[sort(names(x), method = "radix")]
  lapply(x, sort_keys)
}
canonical <- function(x) {
  sort_keys(jsonlite::fromJSON(jsonlite::toJSON(x, auto_unbox = TRUE, null = "null", na = "null"),
    simplifyVector = FALSE
  ))
}
classifier <- list.files(file.path(root, "classifiers/g36-mzvav/vectors"),
  pattern = "^case[.]json$", recursive = TRUE, full.names = TRUE
)
for (path in classifier) {
  case <- read_json(path)
  actual <- oba_classify_operating_state(case$binding, read_inputs(file.path(dirname(path), "input.csv")))
  expected <- read_json(file.path(dirname(path), "expected.json"))
  if (!identical(canonical(actual), sort_keys(expected))) stop(paste("classifier mismatch", case$id))
}
aliases <- c(
  temperature = "averagedTemperature", temperature_a = "averagedTemperatureA",
  temperature_b = "averagedTemperatureB"
)
stages <- list.files(file.path(root, "classifiers/g36-mzvav/stages"),
  pattern = "^case[.]json$", recursive = TRUE, full.names = TRUE
)
for (path in stages) {
  case <- read_json(path)
  windows <- case$smoothingWindows
  if (is.null(windows)) windows <- list(list(role = case$smoothedRole, seconds = case$windowSeconds))
  config <- list(
    fan = list(
      role = case$fanProof$column, source = case$fanProof$source,
      threshold = case$fanProof$threshold
    ),
    windows = lapply(windows, function(w) {
      list(role = w$role, seconds = w$seconds, diagnostic = aliases[[w$role]])
    }), current_required = unlist(case$currentRequiredRoles),
    max_gap_seconds = case$maxGapSeconds, coverage_floor = case$coverageFloor,
    confirmation_seconds = case$confirmationSeconds
  )
  if (!is.null(case$allowedStates)) {
    config$gate <- list(role = "operating_state", allowed = unlist(case$allowedStates))
  }
  kernel <- switch(case$predicate,
    "processed_temperature > 0" = function(current, processed) processed[["temperature"]] > 0,
    "processed_temperature > target" = function(current, processed) {
      processed[["temperature"]] > processed[["target"]]
    },
    "processed_temperature_a > 0 AND processed_temperature_b > 0" = function(current, processed) {
      processed[["temperature_a"]] > 0 && processed[["temperature_b"]] > 0
    },
    stop("unsupported literal utility kernel")
  )
  output <- oba_evaluate_stages(read_inputs(file.path(dirname(path), "input.csv")), config, kernel)
  actual <- list(
    raw = I(output$raw), confirmed = I(output$confirmed), summary = attr(output, "summary"),
    diagnostics = lapply(attr(output, "diagnostics"), I)
  )
  expected <- read_json(file.path(dirname(path), "expected.json"))
  if (!identical(canonical(actual[names(expected)]), sort_keys(expected))) stop(paste("stage mismatch", case$id))
}
cat(sprintf("Native utilities: %d classifiers + %d stages passed\n", length(classifier), length(stages)))
