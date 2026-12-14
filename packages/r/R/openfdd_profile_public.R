.oba_source_public <- function(card, data, params, streaming, capture) {
  status <- card$implementations$r$status
  admitted <- is.character(status) && length(status) == 1 && !is.na(status) &&
    status %in% c("implemented", "verified")
  if (!admitted) {
    stop(structure(
      list(message = paste("not_implemented: no admitted R capability for", card$id), call = NULL),
      class = c("oba_not_implemented", "error", "condition")
    ))
  }
  if (!identical(streaming, FALSE)) {
    .oba_source_error(
      "unsupported_streaming", "This retrospective Source profile is batch-only", "/streaming"
    )
  }
  registry <- .oba_source_registry()
  profile <- .oba_source_profile(card$id, registry)
  .oba_source_card(card, profile)
  result <- .oba_source_fold(card$id, data, params, diagnostics = capture)
  frame <- data.frame(
    timestamp_utc = data$timestamp_utc,
    raw = vapply(result$raw, identity, NA),
    confirmed = vapply(result$confirmed, identity, NA),
    stringsAsFactors = FALSE
  )
  attr(frame, "profileId") <- result$profileId
  attr(frame, "summary") <- result$summary
  attr(frame, "sourceSummary") <- result$sourceSummary
  if (capture) {
    attr(frame, "diagnostics") <- result$diagnostics
    attr(frame, "sourceExecution") <- result$sourceExecution
  }
  frame
}

.oba_source_public_fields <- function(frame, capture = FALSE) {
  # list() retains sourceSummary=NULL even though a NULL R attribute is absent.
  result <- list(
    profileId = attr(frame, "profileId"),
    raw = as.list(frame$raw), confirmed = as.list(frame$confirmed),
    summary = attr(frame, "summary"), sourceSummary = attr(frame, "sourceSummary")
  )
  if (capture) {
    result$diagnostics <- attr(frame, "diagnostics")
    result$sourceExecution <- attr(frame, "sourceExecution")
  }
  result
}

#' Evaluate with actual native operand diagnostics
#' @param rule_id A value returned by [oba_rules()].
#' @param data One equipment's observations. Canonical rules require UTC POSIXct;
#'   Source profiles also admit complete UTC ISO strings or unique binary64 microticks.
#' @param params Named finite numeric SI parameter overrides.
#' @param streaming FALSE. Source retrospective profiles explicitly reject TRUE.
#' @return The [oba_run()] data frame with actual diagnostics attributes. For Source
#'   profiles, sourceExecution contains admitted wire inputs, typed literals, exact
#'   clock microticks, suppression and held totals captured by the same evaluation.
#' @export
oba_run_with_diagnostics <- function(rule_id, data, params = list(), streaming = FALSE) {
  card <- oba_describe(rule_id)
  if (!is.null(card$pipeline$profile)) {
    return(.oba_source_public(card, data, params, streaming, TRUE))
  }
  oba_run(rule_id, data, params, streaming)
}
