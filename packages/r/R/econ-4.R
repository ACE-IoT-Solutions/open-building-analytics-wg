# ECON-4 estimates outdoor fraction from the qualified mixed/return/intake boundary.
# Selected arithmetic still executes when a zero minimum makes the comparison NULL.
.oba_econ_predicate_4 <- function(row, p) {
  mixed <- row$mixed_air_temperature
  return_air <- row$return_air_temperature
  outdoor <- row$outdoor_air_intake_temperature
  if (anyNA(c(mixed, return_air, outdoor))) {
    return(FALSE)
  }
  if (abs(.oba_econ_op(return_air, outdoor, "-")) <= p$oat_rat_delta_min) {
    return(FALSE)
  }
  minimum <- row$outdoor_air_intake_minimum
  threshold <- if (is.na(minimum) || minimum < 0 || minimum > 100) {
    p$oa_min_pct
  } else if (minimum == 0) {
    NA_real_
  } else {
    max(.oba_econ_op(minimum, p$oa_min_margin_pct, "-"), 0)
  }
  numerator <- .oba_econ_op(mixed, return_air, "-")
  denominator <- .oba_econ_op(outdoor, return_air, "-")
  if (denominator == 0) {
    return(FALSE)
  }
  ratio <- .oba_econ_op(numerator, denominator, "/")
  estimate <- .oba_econ_op(ratio, 100, "*")
  !is.na(threshold) && estimate < threshold
}
