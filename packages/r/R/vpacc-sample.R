.oba_vp_occupancy <- function(value, encoding, lexical) {
  if (encoding == "boolean") {
    if (is.logical(value) && !is.object(value) && length(value) == 1L &&
          !is.na(value)) {
      return(value)
    }
    return(NA)
  }
  number <- .oba_vp_number(value, lexical)
  if (!is.finite(number) || !number %in% c(0, 1)) {
    return(NA)
  }
  number == 1
}

.oba_vp_sample <- function(id, columns, roles, row, calibration, upper, lower, lexical) {
  cell <- function(role) {
    .oba_vp_number(
      .oba_vp_get(columns, roles[[role]], lexical)[[row]],
      lexical
    )
  }
  result <- list(error = NULL, z = NULL, reason = NULL, forced = FALSE, upper = 0, lower = 0)
  if (id == "vpacc.reheat-differential") {
    command <- cell("reheatCommand")
    if (!is.finite(command)) {
      result$reason <- "missing_required_input"
      return(result)
    }
    if (command < 0 || command > 100) {
      result$reason <- "input_ineligible"
      return(result)
    }
    if (command > 0) {
      result$error <- 0
      result$forced <- TRUE
      return(result)
    }
    operands <- c(cell("downstreamTemperature"), cell("upstreamTemperature"))
  } else if (id == "vpacc.airflow") {
    operands <- c(cell("flow"), cell("flowSetpoint"))
  } else {
    operands <- c(cell("zoneTemperature"), cell("heatingSetpoint"), cell("coolingSetpoint"))
  }
  if (any(!is.finite(operands))) {
    result$reason <- "missing_required_input"
    return(result)
  }
  if (id == "vpacc.zone-temperature") {
    if (operands[2L] > operands[3L]) {
      result$reason <- "input_ineligible"
      return(result)
    }
    error <- if (operands[1L] > operands[3L]) {
      operands[1L] - operands[3L]
    } else if (operands[1L] < operands[2L]) {
      operands[1L] - operands[2L]
    } else {
      0
    }
  } else {
    error <- operands[1L] - operands[2L]
  }
  result$reason <- "arithmetic_unavailable"
  if (!is.finite(error)) {
    return(result)
  }
  result$error <- error
  centered <- error - calibration$mu
  if (!is.finite(centered)) {
    return(result)
  }
  z <- centered / calibration$sigma
  if (!is.finite(z)) {
    return(result)
  }
  result$z <- z
  upper_added <- upper + z
  if (!is.finite(upper_added)) {
    return(result)
  }
  upper_candidate <- upper_added - calibration$kPlus
  if (!is.finite(upper_candidate)) {
    return(result)
  }
  lower_added <- lower + z
  if (!is.finite(lower_added)) {
    return(result)
  }
  lower_candidate <- lower_added + calibration$kMinus
  if (!is.finite(lower_candidate)) {
    return(result)
  }
  # Commit both directions only after every ordered operation succeeds.
  result$upper <- if (upper_candidate > 0) upper_candidate else 0
  result$lower <- if (lower_candidate < 0) lower_candidate else 0
  result$reason <- NULL
  result
}
