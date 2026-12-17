.oba_vp_selector <- function(rule_id) {
  if (!.oba_vp_string(rule_id) || !rule_id %in% .oba_vp_ids()) {
    .oba_vp_error("unknown_rule", "/ruleId")
  }
  invisible(rule_id)
}

.oba_vp_card <- function(card, id) {
  if (!is.list(card) || !is.list(card[["pipeline", exact = TRUE]])) {
    return(FALSE)
  }
  pipeline <- card[["pipeline", exact = TRUE]][["vpacc", exact = TRUE]]
  is.list(card) && identical(card[["id", exact = TRUE]], id) && is.list(pipeline) &&
    identical(pipeline[["policyId", exact = TRUE]], .oba_vp_policy()) &&
    identical(pipeline[["channel", exact = TRUE]], sub("^vpacc[.]", "", id)) &&
    .oba_r_admitted(card)
}

.oba_vp_admission <- function(rule_id) {
  .oba_vp_selector(rule_id)
  card <- tryCatch(oba_describe(rule_id), error = function(error) NULL)
  if (is.null(card) || !.oba_vp_card(card, rule_id)) {
    stop(structure(list(
      message = paste(
        "not_implemented: no admitted R VPACC capability for",
        rule_id
      ),
      call = NULL
    ), class = c("oba_not_implemented", "error", "condition")))
  }
  invisible(card)
}

.oba_vp_available_rules <- function() {
  directory <- system.file("cards", package = "openbuildinganalytics")
  if (!nzchar(directory)) {
    return(character())
  }
  ids <- .oba_vp_ids()
  ids[vapply(ids, function(id) {
    path <- file.path(directory, paste0(id, ".json"))
    if (!file.exists(path)) {
      return(FALSE)
    }
    tryCatch(.oba_vp_card(jsonlite::fromJSON(path, simplifyVector = FALSE), id),
      error = function(error) FALSE
    )
  }, FALSE)]
}

.oba_vp_generic <- function(rule_id) {
  .oba_vp_admission(rule_id)
  stop(structure(
    list(
      message = "batch_only: use oba_run_vpacc for the full VPACC result",
      call = NULL
    ),
    class = c("oba_vpacc_batch_only", "error", "condition")
  ))
}

#' Evaluate one explicitly commissioned VPACC channel batch
#' @param rule_id One of the three fixed VPACC channel identifiers.
#' @param frame Original-order wire list with timestamps, equipment_ids and named
#'   columns, or a data frame with explicit timestamp_utc and equipment_id columns.
#'   Clocks are exact UTC calendar strings or individually unique binary64-second
#'   microtick coordinates. POSIXct/POSIXlt are never implicitly converted.
#' @param vpacc_binding Explicit own-equipment topology, roles, occupancy encoding
#'   and commissioned calibration. No calibration defaults or fitting are supplied.
#' @param params Optional coverageFloor reporting override, default zero.
#' @return Exactly policyId, raw, confirmed, diagnostics and summary. Typed native
#'   refusals have class oba_vpacc_error and code/path. Unavailable cards raise
#'   oba_not_implemented before inspecting payloads. Educational reference
#'   screening logic; these results are not commissioned controls or certificates.
#' @importFrom utils head tail
#' @export
oba_run_vpacc <- function(rule_id, frame, vpacc_binding, params = list()) {
  .oba_vp_admission(rule_id)
  .oba_vp_evaluate(rule_id, frame, vpacc_binding, params)
}

#' Evaluate a VPACC lexical JSON request
#' @param rule_id Separately selected fixed channel ID; embedded ruleId is metadata.
#' @param request_json One JSON request object containing frame, vpaccBinding and
#'   optional params. Accepts plain scalar text, exact scalar class-json text or
#'   unclassed raw UTF8 bytes. Marked non-UTF8 host text must be explicitly
#'   converted by the caller. Numbers retain kind until their consuming phase.
#' @return A JSON string containing the full native success or code/path refusal
#'   envelope. Availability remains a typed exception outside the native wire ABI.
#' @export
oba_run_vpacc_json <- function(rule_id, request_json) {
  actual <- tryCatch(
    {
      .oba_vp_admission(rule_id)
      request <- .oba_vp_json_parse(request_json)
      if (!.oba_vp_object(request, TRUE)) .oba_vp_error("invalid_configuration", "")
      .oba_vp_evaluate(rule_id, .oba_vp_get(request, "frame", TRUE), .oba_vp_get(
        request,
        "vpaccBinding", TRUE
      ),
      .oba_vp_get(request, "params", TRUE),
      lexical = TRUE
      )
    },
    oba_vpacc_error = function(error) {
      list(policyId = .oba_vp_policy(), error = list(code = error$code, path = error$path))
    }
  )
  .oba_vp_json_write(actual)
}
