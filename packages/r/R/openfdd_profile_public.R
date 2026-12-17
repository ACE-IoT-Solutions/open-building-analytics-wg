.oba_source_public <- function(card, data, params, streaming, capture) {
  if (!.oba_r_admitted(card)) {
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
#' @param apar_binding Explicit qualified APAR binding; ignored by other families.
#' @param screening_binding Explicit fixed source-screening binding; ignored by other families.
#' @return The [oba_run()] data frame with actual diagnostics attributes. For Source
#'   profiles, sourceExecution contains admitted wire inputs, typed literals, exact
#'   clock microticks, suppression and held totals captured by the same evaluation.
#'   The six source-screening rules provide empty diagnostics and no sourceExecution.
#' @export
oba_run_with_diagnostics <- function(rule_id, data, params = list(), streaming = FALSE,
                                     apar_binding = NULL, screening_binding = NULL) {
  if (rule_id %in% .oba_econ_ids()) .oba_econ_generic(rule_id)
  if (rule_id %in% .oba_sr_ids()) .oba_sr_generic(rule_id)
  if (rule_id %in% .oba_sr_ids(FALSE)) .oba_sr_generic(rule_id, FALSE)
  card <- oba_describe(rule_id)
  if (rule_id %in% .oba_s6_ids()) {
    return(.oba_s6_public_frame(card, data, params, streaming, screening_binding, TRUE))
  }
  if (!is.null(card$pipeline$aircx)) .oba_ac_generic(rule_id)
  if (!is.null(card$pipeline$vpacc)) .oba_vp_generic(rule_id)
  if (!is.null(card$pipeline$apar)) {
    return(.oba_apar_public(rule_id, data, params, streaming, apar_binding))
  }
  if (!is.null(card$pipeline$profile)) {
    return(.oba_source_public(card, data, params, streaming, TRUE))
  }
  oba_run(rule_id, data, params, streaming)
}
