# ECON-6 uses the qualified associated web temperature; absent weather stays missing.
.oba_econ_predicate_6 <- function(row, p) {
  outdoor <- row$weather_service_air_temperature
  damper <- row$outdoor_air_intake_damper_position_command
  !is.na(outdoor) && !is.na(damper) &&
    outdoor < p$econ6_oat_max && damper > p$econ6_damper_max
}
