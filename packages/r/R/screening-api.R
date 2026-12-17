.oba_s6_ids <- function() {
  paste0("openfdd.", c("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1"))
}

.oba_s6_metadata_equal <- function(actual, expected) {
  if (is.null(actual) || is.null(expected)) {
    return(identical(actual, expected))
  }
  if (is.list(actual) && is.list(expected)) {
    if (length(actual) != length(expected)) {
      return(FALSE)
    }
    if (!is.null(names(actual)) || !is.null(names(expected))) {
      if (
        !setequal(names(actual), names(expected)) ||
          anyDuplicated(names(actual)) || anyDuplicated(names(expected))
      ) {
        return(FALSE)
      }
      return(all(vapply(names(expected), function(key) {
        .oba_s6_metadata_equal(actual[[key]], expected[[key]])
      }, FALSE)))
    }
    return(all(vapply(seq_along(expected), function(i) {
      .oba_s6_metadata_equal(actual[[i]], expected[[i]])
    }, FALSE)))
  }
  if (is.numeric(actual) && is.numeric(expected)) {
    return(identical(as.double(actual), as.double(expected), num.eq = FALSE))
  }
  identical(actual, expected)
}

.oba_s6_admission <- function(rule_id, card = NULL) {
  if (
    !is.character(rule_id) || length(rule_id) != 1L || is.na(rule_id) ||
      !rule_id %in% .oba_s6_ids()
  ) {
    .oba_s6_error("unknown_rule", "Unknown fixed source-screening rule", "/ruleId")
  }
  if (is.null(card)) card <- oba_describe(rule_id)
  if (!.oba_r_admitted(card)) {
    stop(structure(
      list(
        message = paste("not_implemented: no admitted R screening capability for", rule_id),
        call = NULL
      ),
      class = c("oba_not_implemented", "error", "condition")
    ))
  }
  definition <- .oba_s6_definition(rule_id)
  pipeline <- list(sourceScreening = list(
    id = "openfdd-ahu-screening-postgres-16b34032-v1",
    sourceRuleId = definition$sourceRuleId, pollSecondsParameter = "pollSeconds"
  ))
  fields <- list(
    id = definition$cardId, family = "openfdd", specVersion = "0.4.0",
    pipeline = pipeline, roles = definition$roles, parameters = definition$parameters
  )
  for (key in names(fields)) {
    if (!.oba_s6_metadata_equal(card[[key, exact = TRUE]], fields[[key]])) {
      .oba_s6_error(
        "invalid_card", "Card differs from immutable screening metadata",
        paste0("/card/", key)
      )
    }
  }
  logic <- card[["logic", exact = TRUE]]
  if (
    !is.list(logic) || !identical(logic[["kind", exact = TRUE]], "procedural") ||
      !.oba_s6_metadata_equal(logic[["steps", exact = TRUE]], definition$steps)
  ) {
    .oba_s6_error(
      "invalid_card", "Card procedure differs from fixed screening profile", "/card/logic"
    )
  }
  if (!identical(card$implementations$r$path, "packages/r/R/screening-engine.R")) {
    .oba_s6_error(
      "invalid_card", "Card differs from native screening path", "/card/implementations/r"
    )
  }
  invisible(card)
}

.oba_s6_available_rules <- function() {
  .oba_s6_ids()[vapply(.oba_s6_ids(), function(id) {
    tryCatch(
      {
        .oba_s6_admission(id)
        TRUE
      },
      error = function(e) FALSE
    )
  }, FALSE)]
}

.oba_s6_public_frame <- function(
  card, data, params, streaming, screening_binding, capture = FALSE
) {
  .oba_s6_admission(card$id, card)
  if (!identical(streaming, FALSE)) {
    .oba_s6_error(
      "unsupported_streaming", "This retrospective screening profile is batch-only",
      "/streaming"
    )
  }
  result <- .oba_screening_candidate(card$id, data, params, screening_binding)
  frame <- data.frame(
    raw = vapply(result$raw, identity, FALSE),
    confirmed = vapply(result$confirmed, identity, FALSE)
  )
  frame$timestamp_utc <- data$timestamp_utc
  frame <- frame[, c("timestamp_utc", "raw", "confirmed"), drop = FALSE]
  attr(frame, "profileId") <- result$profileId
  attr(frame, "summary") <- result$summary
  attr(frame, "sourceSummary") <- result$sourceSummary
  if (capture) attr(frame, "diagnostics") <- list()
  frame
}

#' Evaluate an explicitly bound Open-FDD screening batch exactly
#' @param rule_id One of the six fixed source-screening identifiers.
#' @param data One equipment's original-order data frame with timestamp_utc and
#'   named SI role columns. Clock values are complete UTC text, explicitly UTC
#'   POSIXct or individually unique binary64-second microtick coordinates.
#' @param params Named finite numeric SI parameter overrides.
#' @param screening_binding Explicit equipmentId, identity sourceRoleColumns and
#'   resolvedProofProvenance. No feeding-equipment resolver is inferred.
#' @param streaming FALSE; retrospective forward-held confirmation is batch-only.
#' @return Exactly profileId, raw, confirmed, summary and nullable sourceSummary.
#'   Source decimal summary members remain text. Typed refusals have class
#'   oba_screening_error and code/path/sourceSqlState. Unavailable cards refuse
#'   before inspecting data, parameters or bindings. Educational reference
#'   screening logic, not commissioned controls.
#' @export
oba_run_screening <- function(rule_id, data, params = list(), screening_binding = NULL,
                              streaming = FALSE) {
  .oba_s6_admission(rule_id)
  if (!identical(streaming, FALSE)) {
    .oba_s6_error(
      "unsupported_streaming", "This retrospective screening profile is batch-only",
      "/streaming"
    )
  }
  .oba_screening_candidate(rule_id, data, params, screening_binding)
}
