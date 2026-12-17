# ECON-5 requires a separately validated same-preheat-coil physical binding.
.oba_econ_predicate_5 <- function(row, p) {
  preheat <- row$preheat_heating_coil_outlet_air_temperature
  target <- row$discharge_air_temperature_setpoint
  outdoor <- row$outdoor_air_intake_temperature
  heating <- row$heating_valve_position_command
  if (is.na(heating)) heating <- 0
  if (anyNA(c(preheat, target, outdoor)) || heating <= p$htg_open_min) {
    return(FALSE)
  }
  if (outdoor > target) {
    return(.oba_econ_op(preheat, outdoor, "-") > p$preheat_over)
  }
  if (outdoor < target) {
    return(.oba_econ_op(preheat, target, "-") > p$preheat_over)
  }
  FALSE
}
