# Own AHU SAT setpoint versus the declared affine reset line, not measured SAT/weather.
.oba_reset_1 <- function(values, controls, fan) {
  if (is.na(fan) || fan <= 0.05) {
    return(FALSE)
  }
  sat <- values$discharge_air_temperature_setpoint
  outdoor <- values$outdoor_air_intake_temperature
  if (is.na(sat) || is.na(outdoor)) {
    return(FALSE)
  }
  slope <- .oba_source_num_div(
    .oba_source_literal(controls$reset_slope)$numeric,
    .oba_source_num_parse("100.0")
  )
  reference <- function(name) .oba_source_num_float(.oba_source_literal(controls[[name]])$numeric)
  deviation <- .oba_source_op(outdoor, reference("reset_oat_ref"), "-")
  product <- .oba_source_op(.oba_source_num_float(slope), deviation, "*")
  expected <- .oba_source_op(reference("reset_sat_at_ref"), product, "+")
  residual <- .oba_source_op(sat, expected, "-")
  abs(residual) > reference("reset_err")
}
