.oba_s6_fan <- function(row) {
  value <- row$supply_fan_operating_status
  if (is.na(value)) value <- row$supply_fan_command
  if (is.na(value)) NA else value > 0.05
}

.oba_s6_arithmetic <- function(value) {
  if (!is.finite(value)) {
    .oba_s6_error("source_execution_error", "Source float8 arithmetic overflow", sqlstate = "22003")
  }
  value
}

.oba_s6_raw <- function(id, row, p, fan, startup) {
  if (id == "openfdd.cmd-1") {
    command <- row$supply_fan_command
    status <- row$supply_fan_operating_status
    return(!is.na(command) && !is.na(status) && ((command > 0.05) != (status > 0.05)))
  }
  if (id == "openfdd.ahu-ducthi") {
    pressure <- row$discharge_air_static_pressure
    target <- row$discharge_air_static_pressure_setpoint
    if (is.na(pressure) || is.na(target) || identical(fan, FALSE)) {
      return(FALSE)
    }
    if (is.na(fan) && !(abs(pressure) > p$pressureOnMinimum)) {
      return(FALSE)
    }
    return(pressure > .oba_s6_arithmetic(target + p$ductHighMargin))
  }
  proof <- row$operating_status
  if (p$requireRunProof >= 0.5 && (is.na(proof) || proof <= 0.05)) {
    return(FALSE)
  }
  if (!isTRUE(fan)) {
    return(FALSE)
  }
  if (id == "openfdd.ahu-satdev") {
    if (!startup) {
      return(FALSE)
    }
    supply <- row$discharge_air_temperature
    target <- row$discharge_air_temperature_setpoint
    return(
      !is.na(supply) && !is.na(target) &&
        abs(.oba_s6_arithmetic(supply - target)) > p$satDeviation
    )
  }
  if (id == "openfdd.ahu-simul") {
    heating <- row$heating_valve_position_command
    cooling <- row$cooling_valve_position_command
    return(
      !is.na(heating) && !is.na(cooling) &&
        heating > p$valveOpenPercent && cooling > p$valveOpenPercent
    )
  }
  if (id == "openfdd.dmp-1") {
    command <- row$outdoor_air_intake_damper_position_command
    outdoor <- row$outdoor_air_intake_temperature
    mixed <- row$mixed_air_temperature
    return(
      !is.na(command) && !is.na(outdoor) && !is.na(mixed) && command <= 5 &&
        abs(.oba_s6_arithmetic(mixed - outdoor)) < p$leakDelta
    )
  }
  if (id == "openfdd.vlv-1") {
    command <- row$cooling_valve_position_command
    supply <- row$discharge_air_temperature
    if (is.na(command) || is.na(supply) || command > 5) {
      return(FALSE)
    }
    target <- row$discharge_air_temperature_setpoint
    mixed <- row$mixed_air_temperature
    return(
      (!is.na(target) && supply < .oba_s6_arithmetic(target - p$supplyTemperatureError)) ||
        (!is.na(mixed) && supply < .oba_s6_arithmetic(mixed - p$mixedTemperatureDelta))
    )
  }
  stop("Fixed screening selector was not dispatched")
}
