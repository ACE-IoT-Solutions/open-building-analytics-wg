.oba_econ_binding <- function(definition, value, weather, lexical = FALSE) {
  path <- "/economizerBinding"
  number <- definition$number
  fields <- c("equipmentId", "sourceRoleColumns", "resolvedProofProvenance")
  if (number %in% c(3L, 6L)) {
    fields <- c(fields, "weatherAssociation")
  } else if (!is.null(weather)) {
    .oba_econ_error("invalid_binding", "Weather is not an input for this rule", "/weather")
  }
  if (number == 5L) fields <- c(fields, "preheatCoilBinding")
  if (!.oba_econ_shape(value, fields, lexical)) {
    .oba_econ_error("invalid_binding", "Expected exact equipment binding", path)
  }
  get <- function(key) .oba_ac_get(value, key, lexical)
  equipment <- get("equipmentId")
  if (!.oba_econ_nonblank(equipment, lexical)) {
    .oba_econ_error(
      "invalid_binding", "Expected meaningful equipmentId", paste0(path, "/equipmentId")
    )
  }
  proof <- get("resolvedProofProvenance")
  if (!.oba_econ_shape(proof, c("role", "basis"), lexical) ||
        !.oba_econ_equal(.oba_ac_get(proof, "role", lexical), "operating_status", lexical) ||
        !.oba_econ_nonblank(.oba_ac_get(proof, "basis", lexical), lexical)) {
    .oba_econ_error(
      "invalid_binding", "Explicit proof provenance required",
      paste0(path, "/resolvedProofProvenance")
    )
  }
  if (number %in% c(3L, 6L)) {
    association <- get("weatherAssociation")
    keys <- c("siteId", "historyEquipmentId", "source")
    valid <- .oba_econ_shape(association, keys, lexical)
    if (valid) {
      valid <- all(vapply(keys, function(key) {
        .oba_econ_nonblank(.oba_ac_get(association, key, lexical), lexical)
      }, FALSE)) && .oba_econ_equal(
        .oba_ac_get(association, "historyEquipmentId", lexical), equipment, lexical
      )
    }
    if (!valid) {
      .oba_econ_error(
        "invalid_binding", "Explicit weather association required",
        paste0(path, "/weatherAssociation")
      )
    }
  }
  if (number == 5L) {
    coil <- get("preheatCoilBinding")
    keys <- c(
      "coilId", "heatingCommandRole", "leavingAirTemperatureRole", "sameCoil", "evidenceRef"
    )
    valid <- .oba_econ_shape(coil, keys, lexical)
    if (valid) {
      valid <- .oba_econ_nonblank(.oba_ac_get(coil, "coilId", lexical), lexical) &&
        .oba_econ_nonblank(.oba_ac_get(coil, "evidenceRef", lexical), lexical) &&
        identical(.oba_ac_get(coil, "sameCoil", lexical), TRUE) &&
        .oba_econ_equal(
          .oba_ac_get(coil, "heatingCommandRole", lexical),
          "heating_valve_position_command", lexical
        ) &&
        .oba_econ_equal(
          .oba_ac_get(coil, "leavingAirTemperatureRole", lexical),
          "preheat_heating_coil_outlet_air_temperature", lexical
        )
    }
    if (!valid) {
      .oba_econ_error(
        "invalid_binding", "Qualified same-preheat-coil assertion required",
        paste0(path, "/preheatCoilBinding")
      )
    }
  }
  roles <- get("sourceRoleColumns")
  if (!.oba_econ_object(roles, lexical)) {
    .oba_econ_error(
      "invalid_binding", "Expected role identity map", paste0(path, "/sourceRoleColumns")
    )
  }
  mapped <- character()
  for (key in .oba_ac_keys(roles, lexical)) {
    name <- .oba_ac_character(key, TRUE, ascii = TRUE)
    if (is.null(name) || !name %in% definition$roles ||
          !.oba_econ_equal(.oba_ac_get(roles, key, lexical), key, lexical)) {
      .oba_econ_error(
        "invalid_binding", "Only declared identity roles may be bound",
        .oba_econ_pointer(paste0(path, "/sourceRoleColumns"), key)
      )
    }
    mapped <- c(mapped, name)
  }
  for (name in unlist(definition$config$required)) {
    if (!name %in% mapped) {
      .oba_econ_error(
        "invalid_binding", "Required role is not bound",
        paste0(path, "/sourceRoleColumns/", name)
      )
    }
  }
  list(equipment = equipment, roles = mapped)
}
