.oba_ac_pipeline <- function(card, id) {
  pipeline <- card[["pipeline", exact = TRUE]]
  if (!is.list(pipeline) || !setequal(names(pipeline), "aircx")) {
    return(FALSE)
  }
  fields <- pipeline[["aircx", exact = TRUE]]
  is.list(fields) && setequal(names(fields), c("policyId", "conditionId", "groupId")) &&
    identical(fields[["policyId", exact = TRUE]], .oba_ac_profile()) &&
    identical(fields[["conditionId", exact = TRUE]], id) &&
    identical(fields[["groupId", exact = TRUE]], .oba_ac_group(id))
}

.oba_ac_card <- function(id) {
  path <- system.file("cards", paste0(id, ".json"), package = "openbuildinganalytics")
  if (!nzchar(path)) {
    return(NULL)
  }
  tryCatch(jsonlite::fromJSON(path, simplifyVector = FALSE), error = function(error) NULL)
}

.oba_ac_capability <- function(card, id) {
  if (!is.list(card) || !identical(card[["id", exact = TRUE]], id)) return(FALSE)
  implementations <- card[["implementations", exact = TRUE]]
  if (!is.list(implementations)) return(FALSE)
  capability <- implementations[["r", exact = TRUE]]
  if (!is.list(capability)) return(FALSE)
  status <- capability[["status", exact = TRUE]]
  is.character(status) && is.null(attributes(status)) && length(status) == 1L &&
    !is.na(status) && status %in% c("implemented", "verified") &&
    identical(capability[["path", exact = TRUE]], "packages/r/R/aircx-api.R")
}

.oba_ac_admission <- function(condition_id) {
  if (!.oba_ac_text(condition_id) || !condition_id %in% .oba_ac_ids()) {
    .oba_ac_error("unknown_rule", "/conditionId")
  }
  card <- .oba_ac_card(condition_id)
  if (!.oba_ac_capability(card, condition_id)) .oba_ac_error("not_implemented", "/conditionId")
  if (!.oba_ac_pipeline(card, condition_id)) {
    .oba_ac_error(
      "invalid_configuration",
      "/card/pipeline"
    )
  }
  invisible(card)
}

.oba_ac_available_rules <- function() {
  ids <- .oba_ac_ids()
  ids[vapply(ids, function(id) {
    card <- .oba_ac_card(id)
    .oba_ac_capability(card, id) && .oba_ac_pipeline(card, id)
  }, FALSE)]
}

.oba_ac_generic <- function(id) {
  .oba_ac_admission(id)
  stop(structure(
    list(
      message = "batch_only: use oba_run_aircx for completed AIRCx records",
      call = NULL
    ),
    class = c("oba_aircx_batch_only", "error", "condition")
  ))
}

.oba_ac_configure <- function(condition_id, aircx_binding, parameters, lexical = FALSE) {
  data <- .oba_ac_data()
  spec <- data$conditions[[condition_id, exact = TRUE]]
  config <- .oba_ac_binding(condition_id, aircx_binding, lexical, data)
  resolved <- .oba_ac_parameters(config, parameters, data, spec)
  list(config = config, parameters = resolved, spec = spec)
}

.oba_ac_evaluate <- function(condition_id, frame, aircx_binding, parameters, lexical = FALSE) {
  admitted <- .oba_ac_configure(condition_id, aircx_binding, parameters, lexical)
  rows <- .oba_ac_input(frame, admitted$config, admitted$spec$resultKind == "local-date")
  .oba_ac_run(rows, admitted$config, admitted$parameters, admitted$spec)
}

#' Evaluate one explicitly commissioned AIRCx completed-window batch
#' @param condition_id One of the seventeen fixed AIRCx condition identifiers.
#' @param frame Explicit columns/rows table in original order. Each row owns a
#'   values object and exactly one UTC calendar string or decimal microsecond
#'   string. POSIXct, numeric epoch clocks and implicit data-frame conversion
#'   are not accepted.
#' @param aircx_binding Explicit commissioned equipment, ordered complete
#'   cohorts, units, operation proof, reporting timezone and required schedule.
#' @param parameters Optional named list of selected-condition SI overrides.
#' @return The ten-field completed-record envelope, or exactly error with code
#'   and path. Educational screening reference, not commissioned controls.
#' @export
oba_run_aircx <- function(condition_id, frame, aircx_binding, parameters = NULL) {
  tryCatch(
    {
      .oba_ac_admission(condition_id)
      .oba_ac_evaluate(condition_id, frame, aircx_binding, parameters)
    },
    oba_aircx_error = .oba_ac_envelope
  )
}

#' Validate an AIRCx configuration without an observation table
#' @inheritParams oba_run_aircx
#' @return Only identityColumn, or exactly error with code and path.
#' @export
oba_validate_aircx_config <- function(condition_id, aircx_binding, parameters = NULL) {
  tryCatch(
    {
      .oba_ac_admission(condition_id)
      admitted <- .oba_ac_configure(condition_id, aircx_binding, parameters)
      list(identityColumn = admitted$config$identity)
    },
    oba_aircx_error = .oba_ac_envelope
  )
}

.oba_ac_request <- function(condition_id, request, configuration_only) {
  .oba_ac_admission(condition_id)
  request <- .oba_ac_json_parse(request)
  allowed <- c("aircx_binding", "parameters", if (!configuration_only) "frame")
  if (!.oba_ac_object(request, TRUE) || any(!vapply(
    .oba_ac_keys(request, TRUE),
    function(key) .oba_ac_in(key, allowed, TRUE), FALSE
  ))) {
    .oba_ac_error("invalid_shape", "/request")
  }
  binding <- .oba_ac_get(request, "aircx_binding", TRUE)
  parameters <- .oba_ac_get(request, "parameters", TRUE)
  if (configuration_only) {
    admitted <- .oba_ac_configure(condition_id, binding, parameters, TRUE)
    list(identityColumn = admitted$config$identity)
  } else {
    .oba_ac_evaluate(
      condition_id, .oba_ac_get(request, "frame", TRUE), binding,
      parameters, TRUE
    )
  }
}

#' Evaluate an AIRCx lexical JSON request
#' @inheritParams oba_run_aircx
#' @param request One scalar JSON text, exact scalar class-json carrier, or
#'   unclassed raw UTF8 bytes. Allowed fields are frame, aircx_binding and
#'   parameters. Unicode scalar strings, escaped NUL, decoded duplicate-last
#'   keys and deferred numeric tokens are retained within the 127-container
#'   lexical budget. This lexical policy follows the pinned Rust transport.
#' @return JSON text containing the full completed-record or code/path envelope.
#' @export
oba_run_aircx_json <- function(condition_id, request) {
  result <- tryCatch(.oba_ac_request(condition_id, request, FALSE),
    oba_aircx_error =
      .oba_ac_envelope
  )
  .oba_ac_json_write(result)
}

#' Validate an AIRCx lexical JSON configuration
#' @inheritParams oba_run_aircx
#' @param request One scalar JSON text, exact scalar class-json carrier, or
#'   unclassed raw UTF8 bytes. Only aircx_binding and optional parameters are
#'   accepted; frame is not accepted. The lexical Unicode, duplicate-key and
#'   127-container policy is the same as oba_run_aircx_json.
#' @return JSON containing only identityColumn or the code/path error envelope.
#'   Only aircx_binding and optional parameters are accepted.
#' @export
oba_validate_aircx_config_json <- function(condition_id, request) {
  result <- tryCatch(.oba_ac_request(condition_id, request, TRUE),
    oba_aircx_error =
      .oba_ac_envelope
  )
  .oba_ac_json_write(result)
}
