.oba_vp_registry <- function(id) {
  if (id == "vpacc.airflow") {
    return(list(
      roles = c(
        flow = "terminal_air_volume_flow_rate",
        flowSetpoint = "terminal_active_air_volume_flow_rate_setpoint",
        occupied = "terminal_occupied_operation_status"
      ),
      units = c(flow = "m\u00b3/s", flowSetpoint = "m\u00b3/s", occupied = "1"),
      flags = "pressureIndependent", error = "signed-flow-minus-active-target-v1",
      quantity = "volumeFlowRate", unit = "m\u00b3/s"
    ))
  }
  if (id == "vpacc.zone-temperature") {
    return(list(
      roles = c(
        zoneTemperature = "zone_air_temperature",
        heatingSetpoint = "zone_heating_temperature_setpoint",
        coolingSetpoint = "zone_cooling_temperature_setpoint",
        occupied = "terminal_occupied_operation_status"
      ),
      units = c(
        zoneTemperature = "\u00b0C", heatingSetpoint = "\u00b0C", coolingSetpoint = "\u00b0C",
        occupied = "1"
      ),
      flags = "usableHeating", error = "zone-cold-negative-6994-eq5c-v1",
      quantity = "temperatureDifference", unit = "K"
    ))
  }
  list(
    roles = c(
      upstreamTemperature = "terminal_reheat_entering_air_temperature_reference",
      downstreamTemperature = "terminal_reheat_leaving_air_temperature_reference",
      reheatCommand = "terminal_reheat_position_command",
      occupied = "terminal_occupied_operation_status"
    ),
    units = c(
      upstreamTemperature = "\u00b0C", downstreamTemperature = "\u00b0C", reheatCommand = "%",
      occupied = "1"
    ),
    flags = c("reheatInstalled", "dischargeSensorInstalled"),
    error = "closed-command-downstream-minus-upstream-v1", quantity = "temperatureDifference",
    unit = "K"
  )
}

.oba_vp_common <- function(binding, id, registry, lexical = FALSE) {
  path <- "/vpaccBinding"
  if (!.oba_vp_object(binding, lexical)) .oba_vp_error("invalid_configuration", path)
  for (key in c("policyId", "channel")) {
    value <- .oba_vp_required(binding, key, "invalid_configuration", path, lexical)
    expected <- if (key == "policyId") .oba_vp_policy() else id
    if (!.oba_vp_string(value, lexical) || !.oba_vp_text_equal(value, expected)) {
      .oba_vp_error("invalid_configuration", .oba_vp_pointer(path, key))
    }
  }
  hardware <- .oba_vp_required(binding, "hardwareId", "invalid_binding", path, lexical)
  if (!.oba_vp_nonblank(hardware, lexical)) {
    .oba_vp_error("invalid_binding", paste0(
      path,
      "/hardwareId"
    ))
  }
  structural <- .oba_vp_required(binding, "structural", "invalid_configuration", path, lexical)
  structure_path <- paste0(path, "/structural")
  if (!.oba_vp_object(structural, lexical)) .oba_vp_error("invalid_configuration", structure_path)
  flags <- c("pressureIndependent", "usableHeating", "reheatInstalled", "dischargeSensorInstalled")
  for (key in c(registry$flags, setdiff(flags, registry$flags))) {
    present <- .oba_vp_has(structural, key, lexical)
    if (!present && !key %in% registry$flags) next
    value <- .oba_vp_required(structural, key, "invalid_configuration", structure_path, lexical)
    if (!is.logical(value) || is.object(value) || length(value) != 1L || is.na(value)) {
      .oba_vp_error("invalid_configuration", .oba_vp_pointer(structure_path, key))
    }
  }
  .oba_vp_extras(structural, flags, "invalid_configuration", structure_path, lexical)
  encoding <- .oba_vp_required(binding, "occupancyEncoding", "invalid_configuration", path, lexical)
  encoding_path <- paste0(path, "/occupancyEncoding")
  if (!.oba_vp_object(encoding, lexical)) .oba_vp_error("invalid_configuration", encoding_path)
  kind <- .oba_vp_required(encoding, "kind", "invalid_configuration", encoding_path, lexical)
  if (!.oba_vp_string(kind, lexical) || !.oba_vp_text_in(kind, c("boolean", "numeric-zero-one"))) {
    .oba_vp_error("invalid_configuration", paste0(encoding_path, "/kind"))
  }
  .oba_vp_extras(encoding, "kind", "invalid_configuration", encoding_path, lexical)
  .oba_vp_required(binding, "roles", "invalid_binding", path, lexical)
  .oba_vp_required(binding, "calibration", "invalid_calibration", path, lexical)
  .oba_vp_extras(
    binding, c(
      "policyId", "channel", "hardwareId", "structural", "occupancyEncoding",
      "roles", "calibration", "temperaturePair"
    ), "invalid_configuration",
    path, lexical
  )
  list(
    hardware = hardware, occupancy = kind,
    available = all(vapply(
      registry$flags, function(key) .oba_vp_get(structural, key, lexical),
      FALSE
    ))
  )
}

.oba_vp_thermal_pair <- function(binding, lexical = FALSE) {
  path <- "/vpaccBinding/temperaturePair"
  pair <- .oba_vp_required(binding, "temperaturePair", "invalid_binding", "/vpaccBinding", lexical)
  if (!.oba_vp_object(pair, lexical)) .oba_vp_error("invalid_binding", path)
  kind <- .oba_vp_required(pair, "kind", "invalid_binding", path, lexical)
  if (!.oba_vp_string(kind, lexical) || !.oba_vp_text_in(kind, c(
    "own-reheat-path",
    "qualified-serving-AHU-approximation"
  ))) {
    .oba_vp_error("invalid_binding", paste0(path, "/kind"))
  }
  description <- .oba_vp_required(pair, "description", "invalid_binding", path, lexical)
  if (!.oba_vp_nonblank(description, lexical)) {
    .oba_vp_error("invalid_binding", paste0(
      path,
      "/description"
    ))
  }
  serving <- .oba_vp_required(pair, "servingAhuId", "invalid_binding", path, lexical)
  valid <- if (kind == "qualified-serving-AHU-approximation") {
    .oba_vp_nonblank(
      serving,
      lexical
    )
  } else {
    is.null(serving) || .oba_vp_string(serving, lexical)
  }
  if (!valid) .oba_vp_error("invalid_binding", paste0(path, "/servingAhuId"))
  .oba_vp_extras(pair, c("kind", "description", "servingAhuId"), "invalid_binding", path, lexical)
  invisible(NULL)
}

.oba_vp_roles <- function(binding, registry, lexical = FALSE) {
  path <- "/vpaccBinding/roles"
  roles <- .oba_vp_get(binding, "roles", lexical)
  if (!.oba_vp_object(roles, lexical)) .oba_vp_error("invalid_binding", path)
  for (key in names(registry$roles)) .oba_vp_required(roles, key, "invalid_binding", path, lexical)
  .oba_vp_extras(roles, names(registry$roles), "invalid_binding", path, lexical)
  for (key in names(registry$roles)) {
    role <- .oba_vp_get(roles, key, lexical)
    pointer <- .oba_vp_pointer(path, key)
    if (!.oba_vp_object(role, lexical)) .oba_vp_error("invalid_binding", pointer)
    for (field in c("unit", "column")) {
      expected <- if (field == "unit") registry$units[[key]] else registry$roles[[key]]
      value <- .oba_vp_required(role, field, "invalid_binding", pointer, lexical)
      if (!.oba_vp_string(value, lexical) || !.oba_vp_text_equal(value, expected)) {
        .oba_vp_error("invalid_binding", .oba_vp_pointer(pointer, field))
      }
    }
    .oba_vp_extras(role, c("unit", "column"), "invalid_binding", pointer, lexical)
  }
  invisible(NULL)
}
