.oba_econ_batch_only <- function(streaming) {
  if (!identical(streaming, FALSE)) {
    .oba_econ_error("batch_only", "Economizer screening is retrospective batch logic", "/streaming")
  }
}

.oba_econ_json_result <- function(value) {
  .oba_ac_json_write(tryCatch(value, oba_economizer_error = .oba_econ_envelope))
}

.oba_econ_request <- function(definition, request) {
  value <- .oba_econ_parse(request)
  if (!.oba_econ_object(value, TRUE)) {
    .oba_econ_error("invalid_input", "Expected request object", "/input")
  }
  if (.oba_ac_has(value, "ruleId", TRUE) &&
    !.oba_econ_equal(
      .oba_ac_get(value, "ruleId", TRUE),
      paste0("openfdd.econ-", definition$number), TRUE
    )) {
    .oba_econ_error("invalid_input", "Selected rule differs from request", "/ruleId")
  }
  .oba_econ_candidate(definition, .oba_ac_get(value, "frame", TRUE),
    .oba_ac_get(value, "params", TRUE), .oba_ac_get(value, "economizerBinding", TRUE),
    .oba_ac_get(value, "weather", TRUE),
    lexical = TRUE
  )
}

#' Evaluate a fixed-source economizer screening batch
#' @param rule_id One of openfdd.econ-1 through openfdd.econ-6.
#' @param data Exact timestamps/columns frame or an ordinary native data.frame
#'   with an explicit timestamp_utc column. UTC clocks retain exact microticks.
#' @param params Canonical parameter mapping, or NULL for source defaults.
#' @param economizer_binding Explicit equipment, role and proof provenance binding.
#' @param weather Passive exact weather frame, only for ECON-3 and ECON-6.
#' @param streaming Must be FALSE for this retrospective batch profile.
#' @return The five fields profileId, raw, confirmed, summary and sourceSummary.
#'   Source decimal summaries are strings. No trailing hold is invented. These
#'   are educational reference screening rules, not commissioned controls.
#' @export
oba_run_economizer <- function(
  rule_id, data, params = NULL, economizer_binding = NULL,
  weather = NULL, streaming = FALSE
) {
  definition <- .oba_econ_admission(rule_id)
  .oba_econ_batch_only(streaming)
  .oba_econ_candidate(definition, data, params, economizer_binding, weather)
}

#' Evaluate exact economizer JSON bytes
#' @inheritParams oba_run_economizer
#' @param request Raw UTF8 bytes, plain JSON text or genuine class-json text.
#'   Request fields are frame, params, economizerBinding and optional weather.
#'   A supplied ruleId must match the separately selected rule. Owned Unicode
#'   preserves embedded NUL, null presence and source numeric token kinds.
#' @return JSON text containing the exact five result fields, or a typed error.
#'   Availability and streaming checks precede inspecting the request promise.
#' @export
oba_run_economizer_json <- function(rule_id, request, streaming = FALSE) {
  .oba_econ_json_result({
    definition <- .oba_econ_admission(rule_id)
    .oba_econ_batch_only(streaming)
    .oba_econ_request(definition, request)
  })
}
