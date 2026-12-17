.oba_ac_applicable <- function(row, config, parameters) {
  if (config$id == "aircx.econ.insufficient-outdoor-intake") {
    return(TRUE)
  }
  reference <- if (config$method ==
                     "differential-dry-bulb") {
    row$means$returnTemperature
  } else {
    parameters$fixedHighLimitTemperature
  }
  favorable <- .oba_ac_checked(reference - row$means$outdoorTemperature) >
    parameters$economizerTemperatureMargin
  if (config$id == "aircx.econ.insufficient-economizing") {
    favorable && row$means$coolingCommand > parameters$coolingCallThreshold
  } else {
    !favorable
  }
}

.oba_ac_economizer_row <- function(state, row, parent, observation, gap, config, parameters, spec) {
  sensors <- state$sensors
  if (gap || parent$state != "eligible") {
    reason <- if (gap) "data_gap" else parent$reason
    for (record in .oba_ac_sensor_reset(sensors, row$clock, reason)) {
      .oba_ac_push(
        state,
        "aborted", record
      )
    }
    if (config$id != "aircx.econ.temperature-sensor-inconsistency") {
      .oba_ac_push(state, "aborted", .oba_ac_interrupt(state$bank, row$clock, reason))
    }
  }
  qualification <- if (any(unlist(sensors$latches))) "blocked_problem" else "unknown"
  if (parent$state == "eligible") {
    accepted <- .oba_ac_accept(row, parent, config, parameters$wire, NULL)
    sensor <- .oba_ac_sensor_step(sensors, accepted, config, parameters$wire)
    qualification <- sensor$qualification
    .oba_ac_push(state, "aborted", sensor$aborted)
    sensor_arithmetic <- any(vapply(
      sensor$records,
      function(record) identical(record$reason, "arithmetic_unavailable"), FALSE
    ))
    if (config$id == "aircx.econ.temperature-sensor-inconsistency") {
      for (record in sensor$records) .oba_ac_push(state, "completed", record)
    } else if (qualification != "qualified") {
      reason <- if (qualification == "blocked_problem") "sensor_problem" else "sensor_unknown"
      .oba_ac_push(state, "aborted", .oba_ac_interrupt(state$bank, row$clock, reason))
      observation$collectionEligibility <- "sensor_blocked"
      observation$reason <- reason
    } else {
      applicable <- tryCatch(.oba_ac_applicable(accepted, config, parameters$wire),
        oba_aircx_arithmetic = function(error) NULL
      )
      if (is.null(applicable) || !applicable) {
        reason <- if (is.null(applicable)) "arithmetic_unavailable" else "leaf_not_applicable"
        .oba_ac_push(state, "aborted", .oba_ac_interrupt(state$bank, row$clock, reason))
        observation$collectionEligibility <-
          if (is.null(applicable)) "unknown" else "leaf_not_applicable"
        observation$reason <- reason
      } else {
        result <- .oba_ac_ordinary(state$bank, accepted, config, parameters$wire, spec)
        .oba_ac_push(state, "completed", result$record)
        if (!is.null(result$record) && identical(result$record$reason, "arithmetic_unavailable")) {
          observation$reason <- "arithmetic_unavailable"
        }
      }
    }
    if (sensor_arithmetic) observation$reason <- "arithmetic_unavailable"
  }
  observation$sensorQualification <- qualification
  observation$sensorLatches <- sensors$latches
  observation$sensorPassAtMicros <- lapply(
    sensors$passes,
    function(clock) if (is.null(clock)) NULL else clock$tickText
  )
  observation
}
