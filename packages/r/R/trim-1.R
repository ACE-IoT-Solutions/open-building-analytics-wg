# The caller supplies an already qualified upstream reset-request count; no VAV inference.
.oba_trim_1 <- function(values, controls, fan) {
  if (!is.na(fan) && fan <= 0.05) {
    return(FALSE)
  }
  pressure <- values$discharge_air_static_pressure
  requests <- values$discharge_air_static_pressure_reset_request_count
  if (is.na(pressure) || is.na(requests)) {
    return(FALSE)
  }
  high <- .oba_source_num_float(.oba_source_literal(controls$duct_hi)$numeric)
  low <- .oba_source_num_float(.oba_source_literal(controls$request_lo)$numeric)
  pressure > high && requests <= low
}
