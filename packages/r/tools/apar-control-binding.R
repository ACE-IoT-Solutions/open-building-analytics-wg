apar_control_patch <- function(target, patch) {
  for (key in names(patch)) {
    value <- patch[[key]]
    if (is.list(value) && !is.null(names(value)) && is.list(target[[key]]) &&
        key != "minimumMixingCommand") {
      target[[key]] <- apar_control_patch(target[[key]], value)
    } else target[key] <- list(value)
  }
  target
}

apar_control_refusal <- function(call, code, path = NULL) {
  error <- tryCatch(call(), oba_apar_error = identity)
  if (!inherits(error, "oba_apar_error")) stop("APAR refusal control unexpectedly accepted")
  apar_control_equal(error$code, code, "refusal/code")
  if (!is.null(path)) apar_control_equal(error$path, path, "refusal/path")
  invisible(error)
}

apar_control_configuration <- function(root) {
  data <- apar_control_load(root, "apar-intake/configuration-controls.json")
  count <- 0L
  role <- "heating_valve_position_command"
  for (case in data$cases) {
    binding <- apar_control_binding()
    binding$commands <- list(heatingColumn = role)
    binding$mode <- list(kind = "derived", heatingColumn = role, coolingColumn = "cc",
      mixingColumn = "dmp", minimumMixingCommand = list(column = "minimum"))
    if (!is.null(case$bindingPatch)) binding <- apar_control_patch(binding, case$bindingPatch)
    if (!is.null(case$equipmentId)) binding$equipmentId <- case$equipmentId
    params <- list(occupancyDelaySeconds = 0, modeDelaySeconds = 0, ruleDelaySeconds = 0,
      smoothingWeight = 1)
    if (!is.null(case$parameterPatch)) params <- apar_control_patch(params, case$parameterPatch)
    times <- if ("timestamps" %in% names(case)) case$timestamps else list(0, 60)
    n <- length(times)
    columns <- list(occupied = rep(list(1), n), cc = rep(list(0), n),
      dmp = rep(list(20), n), minimum = rep(list(20), n))
    columns[[role]] <- rep(list(50), n)
    if ("columnValues" %in% names(case)) columns$equipment_id <- case$columnValues
    apar_control_refusal(function() apar_control_lookup(".oba_apar_evaluate")("apar.r04",
      list(timestamps = times, columns = columns), binding, params), case$expectedCode, case$expectedPath)
    count <- count + 1L
  }
  count
}

apar_control_binding_cases <- function(root) {
  data <- apar_control_load(root, "apar-intake/review-supplement/binding-controls.json")
  count <- 0L
  for (case in data$cases) {
    binding <- apar_control_binding()
    if (!is.null(case$suppliedClassifierPolicyId)) {
      binding$mode$provenance$policyId <- case$suppliedClassifierPolicyId
    }
    if (!is.null(case$suppliedClassifierTolerances)) {
      binding$mode$provenance$tolerances <- case$suppliedClassifierTolerances
    }
    columns <- list(occupied = list(1, 1), mode = list(1, 1),
      discharge_air_temperature = list(10, 10), discharge_air_temperature_setpoint = list(0, 0))
    if (!is.null(case$equipment_id)) columns$equipment_id <- case$equipment_id
    id <- "apar.r25"
    if (identical(case$rule, 24.0)) {
      id <- "apar.r24"
      binding$commands <- list(coolingColumn = "cooling_valve_position_command",
        mixingColumn = "outdoor_air_intake_damper_position_command",
        minimumMixingCommand = list(constant = 0))
      columns$mode <- rep(list(case$suppliedMode), 2L)
      columns$cooling_valve_position_command <- list(50, 50)
      columns$outdoor_air_intake_damper_position_command <- rep(list(case$rawMixingCommand), 2L)
    }
    run <- function() apar_control_lookup(".oba_apar_evaluate")(id,
      list(timestamps = c(0, 60), columns = columns), binding,
      list(occupancyDelaySeconds = 0, modeDelaySeconds = 0, ruleDelaySeconds = 0))
    if ("error" %in% names(case$expected)) {
      apar_control_refusal(run, case$expected$error)
    } else {
      actual <- run()
      if ("raw" %in% names(case$expected)) {
        apar_control_equal(actual$raw, rep(list(case$expected$raw), 2L), case$id)
        apar_control_equal(actual$summary$reason, case$expected$reason, case$id)
      }
    }
    count <- count + 1L
  }
  count
}
