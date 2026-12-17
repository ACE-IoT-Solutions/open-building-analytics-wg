.oba_ac_binding <- function(id, binding, lexical, data) {
  get <- function(value, key) .oba_ac_get(value, key, lexical)
  if (!.oba_ac_object(binding, lexical)) .oba_ac_error("invalid_configuration", "/binding")
  check <- .oba_ac_issues(lexical)
  if (!.oba_ac_field_equal(binding, "profileId", .oba_ac_profile(), lexical)) {
    .oba_ac_issue(check, "/binding/profileId", "unsupported_profile")
  }
  if (!.oba_ac_field_equal(binding, "conditionId", id, lexical)) {
    .oba_ac_issue(check, "/binding/conditionId", "condition_group_mismatch")
  }
  group <- .oba_ac_group(id)
  if (!.oba_ac_field_equal(binding, "groupId", group, lexical)) {
    .oba_ac_issue(check, "/binding/groupId", "condition_group_mismatch")
  }
  required <- c(
    "profileId", "conditionId", "groupId", "equipmentId", "identityColumn",
    "reportingTimezone", "intendedSamplePeriodSeconds", "scopeProvenance",
    "proof", "cohorts",
    if (group == "economizer") "economizerMethod" else "optionalTargets"
  )
  unoccupied <- id == "aircx.air.unoccupied-fan-operation"
  if (unoccupied) required <- c(required, "schedule")
  .oba_ac_shape(
    binding, required, if (group == "airside" &&
                             !unoccupied) {
      "schedule"
    } else {
      character()
    },
    "/binding", check
  )
  for (key in c("equipmentId", "identityColumn", "reportingTimezone", "scopeProvenance")) {
    .oba_ac_field_text(binding, key, "/binding", check)
  }
  period <- .oba_ac_number(get(binding, "intendedSamplePeriodSeconds"), lexical)
  if (!is.finite(period) || period <= 0 || period > 300) {
    .oba_ac_issue(check, "/binding/intendedSamplePeriodSeconds")
  }
  zone <- tryCatch(.oba_ac_zone(
    get(binding, "reportingTimezone"), lexical, data,
    "/binding/reportingTimezone"
  ), oba_aircx_error = function(error) {
    .oba_ac_issue(check, "/binding/reportingTimezone", "unsupported_clock")
    NULL
  })
  identity <- get(binding, "identityColumn")
  proof <- get(binding, "proof")
  proof_cohort <- NULL
  kind <- NULL
  if (.oba_ac_shape(proof, c("kind", "cohort"), character(), "/binding/proof", check)) {
    raw_kind <- get(proof, "kind")
    choices <- if (group == "hot-water") "status-any" else c("status-any", "mean-speed")
    if (!.oba_ac_text(raw_kind, lexical)) {
      .oba_ac_issue(check, "/binding/proof/kind")
    } else if (!.oba_ac_in(raw_kind, choices, lexical)) {
      .oba_ac_issue(check, "/binding/proof/kind", "unsupported_topology")
    } else {
      kind <- .oba_ac_character(raw_kind, lexical)
    }
    units <- if (identical(kind, "status-any") || group == "hot-water") {
      "1"
    } else if (identical(kind, "mean-speed")) {
      "%"
    } else {
      c("1", "%")
    }
    proof_cohort <- .oba_ac_binding_cohort(
      get(proof, "cohort"), units,
      "/binding/proof/cohort", identity, check
    )
  }
  roles <- switch(group,
    airside = c(
      supplyTemperature = "\u00b0C", ductPressure = "Pa", zoneDampers = "%",
      zoneReheat = "%"
    ),
    economizer = c(
      outdoorTemperature = "\u00b0C", returnTemperature = "\u00b0C",
      mixedTemperature = "\u00b0C",
      coolingCommand = "%", outdoorDamperCommand = "%"
    ),
    `hot-water` = c(
      loopPressure = "Pa", supplyWaterTemperature = "\u00b0C",
      returnWaterTemperature = "\u00b0C", pumpCommands = "%"
    )
  )
  global_roles <- names(roles)
  if (id == "aircx.hw.high-loop-pressure") roles <- c(roles, outdoorTemperature = "\u00b0C")
  optional_role <- if (group == "hot-water") "outdoorTemperature" else character()
  cohorts <- get(binding, "cohorts")
  prepared <- list()
  if (.oba_ac_shape(
    cohorts, names(roles), setdiff(optional_role, names(roles)),
    "/binding/cohorts", check
  )) {
    for (role in unique(c(names(roles), optional_role))) {
      if (!.oba_ac_has(cohorts, role, lexical)) next
      unit <- if (role %in% names(roles)) roles[[role]] else "\u00b0C"
      prepared[role] <- list(.oba_ac_binding_cohort(
        get(cohorts, role), unit,
        .oba_ac_join("/binding/cohorts/", role),
        identity, check
      ))
    }
  }
  targets <- list()
  method <- NULL
  if (group == "economizer") {
    raw_method <- get(binding, "economizerMethod")
    if (!.oba_ac_text(raw_method, lexical)) {
      .oba_ac_issue(check, "/binding/economizerMethod")
    } else if (!.oba_ac_in(raw_method, c("differential-dry-bulb", "fixed-high-limit"), lexical)) {
      .oba_ac_issue(check, "/binding/economizerMethod", "unsupported_topology")
    } else {
      method <- .oba_ac_character(raw_method, lexical)
    }
  } else {
    units <- if (group == "airside") {
      c(
        supplyTemperatureTarget = "\u00b0C",
        ductPressureTarget = "Pa"
      )
    } else {
      c(loopPressureTarget = "Pa", supplyWaterTemperatureTarget = "\u00b0C")
    }
    options <- get(binding, "optionalTargets")
    if (.oba_ac_shape(options, names(units), character(), "/binding/optionalTargets", check)) {
      for (role in names(units)) {
        value <- get(options, role)
        path <- .oba_ac_join("/binding/optionalTargets/", role)
        absent <- .oba_ac_object(value, lexical) && .oba_ac_field_equal(
          value, "kind",
          "absent", lexical
        )
        if (absent) {
          .oba_ac_shape(value, c("kind", "reason"), character(), path, check)
          .oba_ac_field_text(value, "reason", path, check)
          targets[role] <- list(list(absent = TRUE))
        } else {
          target <- .oba_ac_binding_cohort(value, units[[role]], path, identity, check)
          if (!is.null(target)) target$absent <- FALSE
          targets[role] <- list(target)
        }
      }
    }
  }
  schedule <- NULL
  if (.oba_ac_has(binding, "schedule", lexical)) {
    schedule <- .oba_ac_schedule(get(binding, "schedule"), "/binding/schedule", check)
  }
  declarations <- c(
    list(proof_cohort), prepared,
    Filter(function(target) !is.null(target) && !isTRUE(target$absent), targets)
  )
  .oba_ac_cohort_uniqueness(declarations, check)
  .oba_ac_finish(check)
  list(
    id = id, group = group, equipment = get(binding, "equipmentId"), identity = identity,
    zone = zone, period = period, proof = list(kind = kind, cohort = proof_cohort),
    cohorts = prepared, targets = targets, method = method, schedule = schedule,
    globalRoles = global_roles, lexical = lexical
  )
}
