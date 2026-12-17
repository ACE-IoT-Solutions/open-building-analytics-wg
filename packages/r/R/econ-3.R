# ECON-3 uses explicitly associated web dry-bulb/dewpoint, not BAS OAT substitutions.
.oba_econ_predicate_3 <- function(row, p) {
  db <- row$weather_service_air_temperature
  dp <- row$weather_service_air_dew_point_temperature
  cooling <- row$cooling_valve_position_command
  damper <- row$outdoor_air_intake_damper_position_command
  !anyNA(c(db, dp, cooling, damper)) &&
    db >= p$econ3_db_min && db < p$econ3_db_max && dp < p$econ3_dp_max &&
    cooling > p$clg_open_min && damper < p$econ3_damper_hi
}
