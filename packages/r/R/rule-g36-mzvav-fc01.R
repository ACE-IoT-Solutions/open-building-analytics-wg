.oba_fc01 <- function(v, p) {
  v[["discharge_air_static_pressure"]] <
    v[["discharge_air_static_pressure_setpoint"]] - p$pressureError &&
    v[["supply_fan_speed_command"]] >= p$fullLoadThreshold - p$fanSpeedError
}
