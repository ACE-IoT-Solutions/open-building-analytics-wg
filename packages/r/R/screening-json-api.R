.oba_s6_json_error <- function(error) {
  fields <- unclass(error)
  code <- fields[["code", exact = TRUE]]
  path <- fields[["path", exact = TRUE]]
  if (inherits(error, "oba_not_implemented")) {
    code <- "not_implemented"
    path <- "/ruleId"
  }
  list(error = list(
    code = code, path = path, message = fields[["message", exact = TRUE]],
    sourceSqlState = fields[["sourceSqlState", exact = TRUE]],
    classification = fields[["classification", exact = TRUE]]
  ))
}

.oba_s6_json_result <- function(value) {
  result <- tryCatch(
    value,
    oba_screening_error = .oba_s6_json_error,
    oba_not_implemented = .oba_s6_json_error
  )
  .oba_ac_json_write(result)
}

.oba_s6_batch_only <- function(streaming) {
  if (!identical(streaming, FALSE)) {
    .oba_s6_error(
      "unsupported_streaming", "This retrospective screening profile is batch-only",
      "/streaming"
    )
  }
  invisible(NULL)
}

#' Evaluate an exact source-screening JSON request
#' @inheritParams oba_run_screening
#' @param request Scalar JSON text, a genuine class-json text carrier, or unclassed
#'   raw UTF8 bytes. Fields are input, screeningBinding and optional params. Input
#'   contains timestamps and columns; timestamps use tagged Utc, Seconds or
#'   Microseconds values. Integer microsecond tokens retain their exact decimal
#'   value. Unicode strings, including escaped NUL, remain owned lexical values.
#' @return JSON text containing exactly profileId, raw, confirmed, summary and
#'   sourceSummary, or an error with code, path, message, sourceSqlState and
#'   classification. Optional error members are explicit nulls. Unavailable cards
#'   refuse before inspecting request. The lexical parser's container budget is
#'   separate from the existing data-frame API. These are educational reference
#'   screening rules, not commissioned controls.
#' @export
oba_run_screening_json <- function(rule_id, request, streaming = FALSE) {
  .oba_s6_json_result({
    .oba_s6_admission(rule_id)
    .oba_s6_batch_only(streaming)
    .oba_s6_wire_json(rule_id, request)
  })
}

#' Evaluate exact source-screening CSV bytes with a JSON configuration
#' @inheritParams oba_run_screening
#' @param csv Unclassed raw UTF8 bytes or scalar CSV text. A deferred readBin call
#'   is evaluated only after admission, parameter and binding checks. CSV headers
#'   and equipment identities retain exact Unicode, including embedded NUL.
#' @param configuration JSON text or raw UTF8 containing screeningBinding and
#'   optional params. Configuration is checked before CSV is inspected. Role
#'   bindings are explicit identity mappings; no equipment resolver is inferred.
#' @return The same JSON result or typed error envelope as
#'   [oba_run_screening_json()]. Original row order and source decimal summaries
#'   are retained. File paths are supplied through the caller's deferred readBin
#'   expression; csv is never guessed to be a path.
#' @export
oba_run_screening_csv_json <- function(rule_id, csv, configuration, streaming = FALSE) {
  .oba_s6_json_result({
    .oba_s6_admission(rule_id)
    .oba_s6_batch_only(streaming)
    .oba_s6_wire_csv(rule_id, csv, configuration)
  })
}
