# ECON-1: own supply fan/startup/proof gates are shared; this is the original CASE predicate.
.oba_econ_predicate_1 <- function(row, p) {
  damper <- row$outdoor_air_intake_damper_position_command
  oat <- row$outdoor_air_intake_temperature
  !is.na(damper) && !is.na(oat) &&
    damper < p$econ1_damper_max && oat > p$econ1_oat_min
}
