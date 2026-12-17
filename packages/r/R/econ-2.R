# ECON-2 deliberately has no fan/startup gate; shared run proof is still applied.
.oba_econ_predicate_2 <- function(row, p) {
  oat <- row$outdoor_air_intake_temperature
  damper <- row$outdoor_air_intake_damper_position_command
  !is.na(oat) && !is.na(damper) &&
    oat > p$econ2_oat_hi && damper > p$econ2_damper
}
