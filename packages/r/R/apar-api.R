.oba_apar_admission <- function(rule_id, streaming) {
  .oba_apar_selector(rule_id)
  card <- tryCatch(oba_describe(rule_id), error = function(error) {
    .oba_apar_error("not_implemented", "/ruleId", "APAR metadata is unavailable")
  })
  if (is.null(card$pipeline$apar) || !.oba_r_admitted(card)) {
    .oba_apar_error("not_implemented", "/ruleId", "no admitted native R APAR capability")
  }
  if (!identical(streaming, FALSE)) {
    .oba_apar_error("unsupported_streaming", "/streaming", "APAR is a batch API")
  }
  invisible(card)
}

.oba_apar_available_rules <- function() {
  ids <- sprintf("apar.r%02d", 1:28)
  directory <- system.file("cards", package = "openbuildinganalytics")
  if (!nzchar(directory)) {
    return(character())
  }
  ids[vapply(seq_along(ids), function(i) {
    .oba_apar_card_available(
      file.path(directory, paste0(ids[i], ".json")), ids[i], i
    )
  }, FALSE)]
}

.oba_apar_card_available <- function(path, id, number) {
  if (!file.exists(path)) {
    return(FALSE)
  }
  tryCatch(
    {
      card <- jsonlite::fromJSON(path, simplifyVector = FALSE)
      is.list(card) && identical(card$id, id) && is.list(card$pipeline) &&
        is.list(card$pipeline$apar) &&
        identical(card$pipeline$apar$policyId, "oba-apar-table-v1") &&
        !is.na(.oba_apar_number(card$pipeline$apar$ruleNumber)) &&
        .oba_apar_number(card$pipeline$apar$ruleNumber) == number && .oba_r_admitted(card)
    },
    error = function(error) FALSE
  )
}

#' Evaluate one explicitly bound APAR AHU batch
#' @param rule_id APAR rule identifier, apar.r01 through apar.r28.
#' @param inputs List of raw numeric UTC-second timestamps and aligned named
#'   columns. Raw JSON kinds remain distinct; logical/text cells are not numbers.
#' @param binding Qualified hardware/context binding from the APAR schema.
#' @param params Named finite numeric SI parameter overrides.
#' @param streaming FALSE; APAR has no streaming endpoint.
#' @return Exactly raw, confirmed, diagnostics, timeline and summary. This is
#'   educational reference screening logic, not commissioned controls.
#' @export
oba_run_apar <- function(rule_id, inputs, binding, params = list(), streaming = FALSE) {
  .oba_apar_admission(rule_id, streaming)
  .oba_apar_evaluate(rule_id, inputs, binding, params)
}

.oba_apar_frame_inputs <- function(data) {
  if (!is.data.frame(data) || anyDuplicated(names(data)) || !"timestamp_utc" %in% names(data)) {
    .oba_apar_error("invalid_input", "/", "expected uniquely named observations with timestamp_utc")
  }
  timestamps <- data[["timestamp_utc", exact = TRUE]]
  roles <- setdiff(names(data), "timestamp_utc")
  columns <- stats::setNames(lapply(roles, function(name) data[[name, exact = TRUE]]), roles)
  list(timestamps = timestamps, columns = columns)
}

.oba_apar_public <- function(rule_id, data, params, streaming, binding) {
  .oba_apar_admission(rule_id, streaming)
  # Configuration errors precede original-clock/shape admission.
  contract <- .oba_apar_contract(rule_id, params)
  resolved <- .oba_apar_binding(binding, contract)
  inputs <- .oba_apar_input_shape(.oba_apar_frame_inputs(data), resolved, contract$description)
  inputs$timestamps <- .oba_apar_clock_transport(inputs$timestamps)
  input <- .oba_apar_input(inputs, resolved, contract$description)
  result <- .oba_apar_fold(input, resolved, contract)
  frame <- data.frame(
    timestamp_utc = input$timestamps, raw = result$raw,
    confirmed = result$confirmed, stringsAsFactors = FALSE
  )
  attr(frame, "diagnostics") <- result$diagnostics
  attr(frame, "timeline") <- result$timeline
  attr(frame, "summary") <- result$summary
  frame
}

.oba_apar_transport_evaluate <- function(rule_id, inputs, binding, params = list(),
                                         streaming = FALSE) {
  .oba_apar_admission(rule_id, streaming)
  contract <- .oba_apar_contract(rule_id, params)
  resolved <- .oba_apar_binding(binding, contract)
  shaped <- .oba_apar_input_shape(inputs, resolved, contract$description)
  shaped$timestamps <- .oba_apar_clock_transport(shaped$timestamps)
  input <- .oba_apar_input(shaped, resolved, contract$description)
  .oba_apar_fold(input, resolved, contract)
}

.oba_apar_wire_fields <- function(result) {
  list(
    raw = as.list(result$raw), confirmed = as.list(result$confirmed),
    diagnostics = lapply(result$diagnostics, as.list),
    timeline = lapply(result$timeline, as.list), summary = result$summary
  )
}
