.oba_sr_generic <- function(id, schedule = TRUE) {
  .oba_sr_admission(id, schedule)
  .oba_sr_error(
    "batch_only", if (schedule) "/ruleId" else "/rule_id", schedule,
    .oba_sr_sources(schedule)[match(id, .oba_sr_ids(schedule))]
  )
}

.oba_sr_json_result <- function(value) {
  .oba_ac_json_write(tryCatch(value, oba_schedule_reset_error = .oba_sr_envelope))
}

.oba_sched_request <- function(definition, request) {
  value <- tryCatch(.oba_ac_json_parse(request), oba_aircx_error = function(error) {
    .oba_sr_error("request_shape", "", TRUE, NULL, "Request must be strict JSON.")
  })
  if (.oba_ac_object(value, TRUE) &&
        .oba_ac_equal(.oba_ac_get(value, "profile", TRUE), .oba_sr_profile())) {
    selected <- .oba_ac_get(value, "ruleId", TRUE)
    known <- .oba_sr_sources()
    if (any(vapply(known, function(id) .oba_ac_equal(selected, id), FALSE)) &&
          !.oba_ac_equal(selected, definition$source)) {
      .oba_sr_error(
        "invalid_configuration", "/ruleId", TRUE, definition$source,
        "Selected rule and request disagree."
      )
    }
  }
  input <- .oba_sched_admit(definition, value)
  tryCatch(
    switch(input$source,
      "SCHED-1" = .oba_sched_1(input),
      "SCHED-247" = .oba_sched_247(input),
      "SCHED-MOTOR-OFFHRS" = .oba_sched_motor(input),
      "SHORT-CYCLE" = .oba_short_cycle(input)
    ),
    oba_source_error = function(error) {
      if (!unclass(error)$code %in% c(
        "float_overflow", "float_underflow",
        "unsupported_source_scalar", "division_by_zero"
      )) {
        stop(error)
      }
      .oba_sr_error("source_execution", "", TRUE, input$source, "Source execution failed.")
    }
  )
}

.oba_rt_request <- function(definition, request) {
  value <- tryCatch(.oba_ac_json_parse(request),
    oba_aircx_error = function(error) .oba_sr_error("shape", "", FALSE)
  )
  input <- .oba_rt_admit(definition, value)
  tryCatch(.oba_rt_fold(input), oba_source_error = function(error) {
    if (!unclass(error)$code %in% c("float_overflow", "float_underflow", "division_by_zero")) {
      stop(error)
    }
    .oba_sr_error("source_execution_error", "/history", FALSE)
  })
}

#' Evaluate the closed original schedule/runtime source profile
#' @param rule_id Canonical openfdd.sched-1, openfdd.sched-247,
#'   openfdd.sched-motor-offhrs or openfdd.short-cycle identifier.
#' @param request Complete JSON text or raw UTF8 source request. Source-profile
#'   roles and units remain explicit, including kW power, percent satisfaction,
#'   exact UTC clocks and the declared one-equipment binding. Canonical SI
#'   carriers must adapt W to kW explicitly before constructing this profile.
#' @param streaming Must be FALSE. Retrospective windows cannot be streamed.
#' @return JSON containing profile, ruleId, equipmentId, summary and trace, or
#'   the complete kind/path/message refusal. Availability precedes request access.
#'   Educational reference screening, not commissioned controls.
#' @export
oba_run_schedule_runtime_json <- function(rule_id, request, streaming = FALSE) {
  .oba_sr_json_result({
    definition <- .oba_sr_admission(rule_id)
    if (!identical(streaming, FALSE)) .oba_sr_generic(rule_id)
    .oba_sched_request(definition, request)
  })
}

#' Evaluate the closed original RESET/TRIM source profile
#' @param rule_id Canonical openfdd.reset-1 or openfdd.trim-1 identifier.
#' @param request Complete JSON text or raw UTF8 request with profile_id,
#'   rule_id, poll_seconds, parameters and history. Exact equipment identities,
#'   original input order, UTC microseconds and source decimal strings survive.
#' @param streaming Must be FALSE for this retrospective batch profile.
#' @return Exact timeline/source_summary JSON or the native code/path refusal,
#'   with SQLSTATE22003 for a reached source arithmetic range failure. This is
#'   educational screening and supplies no control action or VAV aggregation.
#' @export
oba_run_reset_trim_json <- function(rule_id, request, streaming = FALSE) {
  .oba_sr_json_result({
    definition <- .oba_sr_admission(rule_id, FALSE)
    if (!identical(streaming, FALSE)) .oba_sr_generic(rule_id, FALSE)
    .oba_rt_request(definition, request)
  })
}
