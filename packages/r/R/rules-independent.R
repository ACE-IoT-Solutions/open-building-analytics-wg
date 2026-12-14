.oba_diagnostic_names <- function() {
  c(
    mixed_air_temperature = "averagedMixedAirTemperature",
    return_air_temperature = "averagedReturnAirTemperature",
    outdoor_air_temperature_reference = "averagedOutdoorAirTemperature",
    discharge_air_temperature = "averagedSupplyAirTemperature",
    cooling_coil_entering_air_temperature_reference =
      "averagedCoolingCoilEnteringAirTemperatureReference",
    cooling_coil_leaving_air_temperature_reference =
      "averagedCoolingCoilLeavingAirTemperatureReference",
    heating_coil_entering_air_temperature_reference =
      "averagedHeatingCoilEnteringAirTemperatureReference",
    heating_coil_leaving_air_temperature_reference =
      "averagedHeatingCoilLeavingAirTemperatureReference"
  )
}

.oba_independent_config <- function(card, p) {
  aliases <- .oba_diagnostic_names()
  windows <- lapply(card$pipeline$smoothing$windows, function(w) {
    diagnostic <- aliases[[w$role]]
    if (is.null(diagnostic)) stop("unbound measurement diagnostic")
    list(role = w$role, seconds = p[[w$secondsParameter]], diagnostic = diagnostic)
  })
  gate <- card$pipeline$operatingStateGate
  if (!is.null(gate)) gate <- list(role = gate$role, allowed = unlist(gate$allowedStates))
  computed <- if (card$id == "g36.mzvav.fc06") {
    c(
      "temperatureSeparation", "estimatedOutdoorAirFraction",
      "minimumOutdoorAirFraction", "inputEligibility"
    )
  } else {
    character()
  }
  list(
    card = card, p = p, windows = windows, gate = gate, computed = computed,
    required = vapply(card$roles$required, `[[`, "", "name"),
    fan = card$pipeline$runProof$statusRole, fan_source = "status",
    threshold = card$pipeline$runProof$threshold
  )
}

.oba_finite <- function(value) {
  if (is.finite(value)) value else NA_real_
}

.oba_compile_kernel <- function(id, roles, p) {
  index <- function(role) {
    found <- match(role, roles)
    if (is.na(found)) stop(paste("unbound native role", role))
    found
  }
  result <- function(raw) list(raw = raw, diagnostics = list())
  if (id %in% c("g36.mzvav.fc02", "g36.mzvav.fc03", "g36.mzvav.fc06")) {
    m <- index("mixed_air_temperature")
    r <- index("return_air_temperature")
    o <- index("outdoor_air_temperature_reference")
    if (id == "g36.mzvav.fc02") {
      return(function(current, processed) {
        result(processed[m] + p$mixedAirError < min(
          processed[r] - p$returnAirError,
          processed[o] - p$outdoorAirError
        ))
      })
    }
    if (id == "g36.mzvav.fc03") {
      return(function(current, processed) {
        result(processed[m] - p$mixedAirError > max(
          processed[r] + p$returnAirError,
          processed[o] + p$outdoorAirError
        ))
      })
    }
    minimum <- index("active_minimum_outdoor_air_volume_flow_rate_setpoint")
    total <- index("air_handling_unit_total_air_volume_flow_rate")
    return(function(current, processed) {
      denominator <- .oba_finite(current[o] - current[r])
      numerator <- .oba_finite(current[m] - current[r])
      separation <- .oba_finite(abs(processed[r] - processed[o]))
      actual <- if (!is.na(denominator) && denominator != 0 && !is.na(numerator)) {
        .oba_finite(100 * (numerator / denominator))
      } else {
        NA_real_
      }
      target <- if (current[total] > 0 && current[minimum] >= 0) {
        .oba_finite(100 * (current[minimum] / current[total]))
      } else {
        NA_real_
      }
      domain <- current[o] != current[r] && current[total] > 0 && current[minimum] >= 0
      eligible <- if (!domain) FALSE else separation >= p$minimumTemperatureSeparation
      raw <- NA
      if (isTRUE(eligible) && !is.na(actual) && !is.na(target)) {
        difference <- .oba_finite(abs(actual - target))
        if (!is.na(difference)) raw <- difference > p$outdoorAirFractionError
      }
      list(raw = raw, diagnostics = list(
        temperatureSeparation = separation,
        estimatedOutdoorAirFraction = actual, minimumOutdoorAirFraction = target,
        inputEligibility = as.double(eligible)
      ))
    })
  }
  if (id %in% c("g36.mzvav.fc05", "g36.mzvav.fc08", "g36.mzvav.fc12")) {
    s <- index("discharge_air_temperature")
    m <- index("mixed_air_temperature")
    if (id == "g36.mzvav.fc05") {
      return(function(current, processed) {
        left <- processed[s] + p$supplyAirError
        right <- processed[m] - p$mixedAirError + p$supplyFanTemperatureRise
        result(left <= right)
      })
    }
    if (id == "g36.mzvav.fc08") {
      threshold <- sqrt(p$supplyAirError^2 + p$mixedAirError^2)
      return(function(current, processed) {
        residual <- .oba_finite((processed[s] - p$supplyFanTemperatureRise) - processed[m])
        result(abs(residual) > threshold)
      })
    }
    return(function(current, processed) {
      left <- (processed[s] - p$supplyAirError) - p$supplyFanTemperatureRise
      right <- processed[m] + p$mixedAirError
      result(left >= right)
    })
  }
  if (id %in% c("g36.mzvav.fc07", "g36.mzvav.fc13")) {
    s <- index("discharge_air_temperature")
    sp <- index("discharge_air_temperature_setpoint")
    heating <- id == "g36.mzvav.fc07"
    command_role <- if (heating) {
      "heating_valve_position_command"
    } else {
      "cooling_valve_position_command"
    }
    command <- index(command_role)
    return(function(current, processed) {
      value <- current[command]
      if (value < 0 || value > 100) {
        return(result(NA))
      }
      if (heating) {
        result(processed[s] < current[sp] - p$supplyAirError && value >= p$fullHeatingCommand)
      } else {
        result(processed[s] > current[sp] + p$supplyAirError && value >= p$fullCoolingCommand)
      }
    })
  }
  if (id %in% c("g36.mzvav.fc09", "g36.mzvav.fc11")) {
    o <- index("outdoor_air_temperature_reference")
    sp <- index("discharge_air_temperature_setpoint")
    if (id == "g36.mzvav.fc09") {
      return(function(current, processed) {
        left <- processed[o] - p$outdoorAirError
        right <- current[sp] - p$supplyFanTemperatureRise + p$supplyAirError
        result(left > right)
      })
    }
    return(function(current, processed) {
      left <- processed[o] + p$outdoorAirError
      right <- current[sp] - p$supplyFanTemperatureRise - p$supplyAirError
      result(left < right)
    })
  }
  if (id == "g36.mzvav.fc10") {
    m <- index("mixed_air_temperature")
    o <- index("outdoor_air_temperature_reference")
    threshold <- sqrt(p$mixedAirError^2 + p$outdoorAirError^2)
    return(function(current, processed) {
      residual <- .oba_finite(processed[m] - processed[o])
      result(abs(residual) > threshold)
    })
  }
  if (id %in% c("g36.mzvav.fc14", "g36.mzvav.fc15")) {
    cooling <- id == "g36.mzvav.fc14"
    prefix <- if (cooling) "cooling" else "heating"
    entering <- index(paste0(prefix, "_coil_entering_air_temperature_reference"))
    leaving <- index(paste0(prefix, "_coil_leaving_air_temperature_reference"))
    rss <- sqrt(p$enteringAirError^2 + p$leavingAirError^2)
    threshold <- if (cooling) {
      rss - p$includedFanTemperatureRise
    } else {
      rss + p$includedFanTemperatureRise
    }
    return(function(current, processed) {
      residual <- if (cooling) {
        processed[entering] - processed[leaving]
      } else {
        processed[leaving] - processed[entering]
      }
      result(.oba_finite(residual) >= threshold)
    })
  }
  stop("unbound native kernel")
}
