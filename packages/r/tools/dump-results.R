#!/usr/bin/env Rscript
# Observed runtime output only; never writes or replaces golden expectations.
suppressPackageStartupMessages(library(openbuildinganalytics))
args <- commandArgs(TRUE)
root <- normalizePath(args[1], mustWork = TRUE)
paths <- list.files(file.path(root, "rules"),
  pattern = "^case[.]json$",
  full.names = TRUE, recursive = TRUE
)
observed <- list()
for (path in paths) {
  folder <- dirname(path)
  card_path <- file.path(dirname(dirname(folder)), "card.yaml")
  if (!file.exists(card_path)) next
  card <- jsonlite::fromJSON(card_path, simplifyVector = FALSE)
  if (!card$id %in% oba_rules()) next
  case <- jsonlite::fromJSON(path, simplifyVector = FALSE)
  source_profile <- !is.null(card$pipeline$profile)
  reader <- if (source_profile) openbuildinganalytics:::.oba_source_csv else openbuildinganalytics:::.oba_csv_frame
  frame <- reader(file.path(folder, "input.csv"))
  params <- case$params
  if (source_profile && !is.null(case$pollSeconds)) params$pollSeconds <- case$pollSeconds
  actual <- oba_run_with_diagnostics(card$id, frame, params)
  if (source_profile) {
    observed[[paste(card$id, case$id, sep = "/")]] <-
      openbuildinganalytics:::.oba_source_public_fields(actual, TRUE)
    next
  }
  timeline <- attr(actual, "timeline")
  observed[[paste(card$id, case$id, sep = "/")]] <- list(
    raw = I(actual$raw), confirmed = I(actual$confirmed), summary = attr(actual, "summary"),
    diagnostics = lapply(attr(actual, "diagnostics"), function(x) I(unname(x))),
    timeline = lapply(timeline, function(x) I(unname(x)))
  )
}
jsonlite::write_json(observed, args[2],
  auto_unbox = TRUE, pretty = FALSE,
  null = "null", na = "null", digits = I(17)
)
cat(sprintf("Observed %d native rule outputs\n", length(observed)))
