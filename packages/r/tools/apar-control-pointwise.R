apar_control_parameters <- function(symbols) {
  list(temperatureAllowance = symbols$et, heatingTolerance = symbols$eh,
    coolingTolerance = symbols$ec, damperTolerance = symbols$ed,
    fractionAllowance = symbols$ef, supplyFanRise = symbols$fs, returnFanRise = symbols$fr,
    minimumTemperatureDifference = symbols$deltaMin, minimumOutdoorFraction = symbols$fmin,
    maximumTransitionsPerHour = symbols$maximumTransitionsPerHour)
}

apar_control_pointwise <- function(root) {
  raw <- apar_control_load(root, "apar-intake/raw-comparison-oracles.json")
  supplement <- apar_control_load(root, "apar-intake/card-authoring-supplement.json")
  scalar <- apar_control_load(root, "apar-s5-supplement/new-scalar-oracles.json")
  groups <- list(raw, list(parameters = raw$parameters, cases = supplement$cases), scalar)
  count <- 0L
  for (group in groups) {
    for (case in group$cases) {
      symbols <- group$parameters
      values <- unlist(case$processedOperands)
      if (!"co" %in% names(values) && !is.null(symbols$co)) values <- c(values, co = symbols$co)
      transitions <- if ("modeTransitionCount" %in% names(values)) values[["modeTransitionCount"]] else NA_real_
      result <- apar_control_lookup(".oba_apar_predicate")(case$rule, values,
        apar_control_parameters(symbols), transitions)
      apar_control_equal(result$raw, case$expectedComparison, case$id)
      count <- count + 1L
    }
  }
  count
}

apar_control_context <- function(root) {
  data <- apar_control_load(root, "apar-intake/context-oracles.json")
  count <- 0L
  for (case in data$cases) {
    input <- case$input
    columns <- list(hc = list(input$hc), cc = list(input$cc), dmp = list(input$dmp),
      minimum = list(input$minimum))
    source <- list(heatingColumn = "hc", coolingColumn = "cc", mixingColumn = "dmp",
      minimumMixingCommand = list(column = "minimum"))
    normalized <- apar_control_lookup(".oba_apar_normalize")(source, columns, 1L)
    actual <- apar_control_lookup(".oba_apar_classify_values")(input$occupied, normalized,
      list(heating = .02, cooling = .02, mixing = .02))
    for (field in c("mode", "reason", "normalized")) {
      apar_control_equal(actual[[field]], case$expected[[field]], paste(case$id, field, sep = "/"))
    }
    count <- count + 1L
  }
  data <- apar_control_load(root, "apar-intake/supplied-mode-oracles.json")
  for (case in data$cases) {
    input <- case$input
    columns <- list(occupied = list(input$occupied), mode = list(input$mode))
    actual <- apar_control_lookup(".oba_apar_context")(apar_control_binding(), columns, 1L)
    for (field in c("mode", "reason", "normalized")) {
      apar_control_equal(actual[[field]], case$expected[[field]], paste(case$id, field, sep = "/"))
    }
    count <- count + 1L
  }
  count
}

apar_control_temporal <- function(root) {
  count <- 0L
  for (name in c("temporal-oracles.json", "default-timing-oracles.json",
    "summary-precedence-oracles.json")) {
    data <- apar_control_load(root, paste0("apar-intake/", name))
    for (case in data$cases) {
      actual <- apar_control_stage(case, data$parameters)
      if (!is.null(case$expected)) expected <- case$expected else {
        expected <- case$summary
        expected$raw <- if ("raw" %in% names(case)) case$raw else apar_control_series(case$expectedRaw)
        expected$confirmed <- if ("confirmed" %in% names(case)) case$confirmed else
          apar_control_series(case$expectedConfirmed)
        if ("expectedMean" %in% names(case)) expected$mean <- apar_control_series(case$expectedMean)
      }
      apar_control_stage_expected(actual, expected, case$id)
      count <- count + 1L
    }
  }
  count
}

apar_control_transition <- function(root) {
  data <- apar_control_load(root, "apar-intake/transition-hour-oracles.json")
  declared <- vapply(openbuildinganalytics::oba_describe("apar.r28")$parameters,
    `[[`, "", "name")
  parameters <- data$parameters[intersect(names(data$parameters), declared)]
  omitted <- data$parameters[setdiff(names(data$parameters), declared)]
  for (key in names(omitted)) {
    candidate <- parameters
    candidate[[key]] <- omitted[[key]]
    error <- tryCatch(apar_control_lookup(".oba_apar_contract")("apar.r28", candidate),
      oba_apar_error = identity)
    apar_control_equal(error$code, "invalid_configuration", paste0("r28/", key, "/code"))
    apar_control_equal(error$path, paste0("/parameters/", key), paste0("r28/", key, "/path"))
  }
  count <- 0L
  for (case in data$cases) {
    times <- apar_control_times(case$times)
    columns <- list(occupied = apar_control_series(case$occupied), mode = apar_control_series(case$mode))
    inputs <- list(timestamps = times, columns = columns)
    actual <- apar_control_lookup(".oba_apar_evaluate")("apar.r28",
      inputs, apar_control_binding(), parameters)
    apar_control_transition_expected(actual, case)
    # Separate private stage test: original non-public delay knobs are present.
    # This does not make undeclared parameters acceptable at the public boundary.
    contract <- apar_control_lookup(".oba_apar_contract")("apar.r28", parameters)
    for (key in names(omitted)) contract$parameters[[key]] <- omitted[[key]]
    binding <- apar_control_lookup(".oba_apar_binding")(apar_control_binding(), contract)
    shaped <- apar_control_lookup(".oba_apar_input")(inputs, binding, contract$description)
    stage <- apar_control_lookup(".oba_apar_fold")(shaped, binding, contract)
    apar_control_transition_expected(stage, case)
    count <- count + 1L
  }
  list(evaluatorCases = count, privateStageCases = count, passedParameters = parameters,
    omittedStageKnobs = omitted, strictUnknownParameterRejections = length(omitted),
    limit = "Filtered evaluator calls do not prove public ignored-knob behavior")
}

apar_control_transition_expected <- function(actual, case) {
  apar_control_equal(actual$raw, apar_control_series(case$expectedRaw), paste0(case$id, "/raw"))
  apar_control_equal(actual$confirmed, apar_control_series(case$expectedConfirmed), paste0(case$id, "/confirmed"))
  apar_control_equal(actual$summary, case$summary, paste0(case$id, "/summary"))
  if ("expectedCount" %in% names(case)) {
    expected <- apar_control_series(case$expectedCount)
    # The authority records internal pre-hour counts; public operands stay null.
    for (i in seq_along(expected)) {
      if (!is.na(actual$diagnostics$knownContextElapsedSeconds[i]) &&
          actual$diagnostics$knownContextElapsedSeconds[i] >= 3600) {
        apar_control_equal(actual$diagnostics$transitionCount[i], expected[[i]],
          paste0(case$id, "/count/", i - 1L))
      } else apar_control_equal(actual$diagnostics$transitionCount[i], NULL, case$id)
    }
  }
}
