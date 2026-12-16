apar_control_runtime_case <- function(case, rule, input = case, parameters = case$parameters) {
  # Frozen supplement field aliases are transport-only; no public parameter aliases.
  if ("damperAllowance" %in% names(parameters)) {
    parameters$damperTolerance <- parameters$damperAllowance
    parameters$damperAllowance <- NULL
  }
  if ("coolingAllowance" %in% names(parameters)) {
    parameters$coolingTolerance <- parameters$coolingAllowance
    parameters$coolingAllowance <- NULL
  }
  tolerances <- list(heating = if (is.null(parameters$heatingTolerance)) .02 else parameters$heatingTolerance,
    cooling = if (is.null(parameters$coolingTolerance)) .02 else parameters$coolingTolerance,
    mixing = if (is.null(parameters$damperTolerance)) .02 else parameters$damperTolerance)
  binding <- apar_control_binding(tolerances)
  times <- if ("timestamps" %in% names(input)) input$timestamps else input$times
  occupied <- input$occupied
  mode <- if ("suppliedMode" %in% names(input)) input$suppliedMode else input$mode
  columns <- list(occupied = occupied, mode = mode)
  aliases <- c(supply = "discharge_air_temperature", mixed = "mixed_air_temperature",
    return = "return_air_temperature", outdoor = "outdoor_air_intake_temperature",
    supplyAirTemperature = "discharge_air_temperature",
    supplyAirTemperatureSetpoint = "discharge_air_temperature_setpoint",
    heatingCommandPercent = "heating_valve_position_command",
    coolingCommandPercent = "cooling_valve_position_command",
    mixingCommandPercent = "outdoor_air_intake_damper_position_command",
    minimumMixingCommandPercent = "effective_minimum_mixing_command_position")
  for (key in intersect(names(aliases), names(input))) columns[[aliases[[key]]]] <- input[[key]]
  commands <- c(heatingColumn = "heating_valve_position_command",
    coolingColumn = "cooling_valve_position_command",
    mixingColumn = "outdoor_air_intake_damper_position_command")
  for (key in names(commands)) {
    if (commands[[key]] %in% names(columns)) binding$commands[[key]] <- commands[[key]]
  }
  if ("minimumMixingCommandPercent" %in% names(input)) {
    binding$commands$minimumMixingCommand <- list(column = "effective_minimum_mixing_command_position")
  }
  apar_control_lookup(".oba_apar_evaluate")(sprintf("apar.r%02d", rule),
    list(timestamps = times, columns = columns), binding, parameters)
}

apar_control_arithmetic_expected <- function(actual, expected, id) {
  for (key in c("raw", "confirmed", "summary")) {
    if (key %in% names(expected)) apar_control_equal(actual[[key]], expected[[key]], paste0(id, "/", key))
  }
  operands <- c(expectedSupplyMean = "averagedSupplyAirTemperature",
    expectedMixedMean = "averagedMixedAirTemperature", supplyMean = "averagedSupplyAirTemperature",
    mixedMean = "averagedMixedAirTemperature", mixingMean = "averagedMixingCommand",
    coolingMean = "averagedCoolingCommand", normalizedHeating = "normalizedHeatingCommand",
    normalizedCooling = "normalizedCoolingCommand", normalizedMixing = "normalizedMixingCommand")
  for (key in intersect(names(operands), names(expected))) {
    apar_control_equal(actual$diagnostics[[operands[[key]]]], expected[[key]], paste0(id, "/", key))
  }
  if ("inputEligibility" %in% names(expected)) {
    flags <- lapply(expected$inputEligibility, as.double)
    apar_control_equal(actual$diagnostics$inputEligibility, flags, paste0(id, "/inputEligibility"))
  }
  if ("arithmeticDiagnostic" %in% names(expected)) {
    flags <- lapply(expected$arithmeticDiagnostic, function(x) as.double(identical(x, "unrepresentable_arithmetic")))
    apar_control_equal(actual$diagnostics$unrepresentableArithmetic, flags, paste0(id, "/arithmetic"))
  }
  if ("unrepresentableArithmetic" %in% names(expected)) {
    apar_control_equal(actual$diagnostics$unrepresentableArithmetic,
      expected$unrepresentableArithmetic, paste0(id, "/arithmetic"))
  }
}

apar_control_arithmetic <- function(root) {
  data <- apar_control_load(root, "apar-intake/arithmetic-eligibility-oracles.json")
  count <- 0L
  for (case in data$cases) {
    if ("processedOperands" %in% names(case)) {
      actual <- apar_control_lookup(".oba_apar_predicate")(case$rule,
        unlist(case$processedOperands), case$parameters)
      apar_control_equal(actual$raw, case$expectedComparison, case$id)
      apar_control_equal(actual$eligible, case$inputEligibility, case$id)
    } else {
      actual <- apar_control_runtime_case(case, case$rule)
      apar_control_arithmetic_expected(actual, case, case$id)
    }
    count <- count + 1L
  }
  data <- apar_control_load(root, "apar-intake/review-supplement/temporal-oracles.json")
  for (case in data$cases) {
    actual <- apar_control_runtime_case(case, case$rule)
    apar_control_arithmetic_expected(actual, case$expected, case$id)
    count <- count + 1L
  }
  data <- apar_control_load(root, "apar-rust-candidate/boolean-controls/controls.json")
  for (case in data$controls) {
    rule <- as.integer(sub("apar.r", "", case$ruleId, fixed = TRUE))
    actual <- apar_control_runtime_case(case, rule, case$input)
    apar_control_arithmetic_expected(actual, case$expected, case$id)
    count <- count + 1L
  }
  gap <- apar_control_load(root, "apar-s5-supplement/bank-reset-oracle.json")$case
  params <- gap$parameters
  params$allowedModes <- list(1)
  actual <- apar_control_stage(gap, params, threshold = 80)
  apar_control_stage_expected(actual, gap$expected, gap$id)
  apar_control_equal(actual$summary, gap$expected$summary, paste0(gap$id, "/summary"))
  count + 1L
}
