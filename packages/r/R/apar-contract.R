.oba_apar_selector <- function(rule_id) {
  if (is.object(rule_id) || !is.character(rule_id) || length(rule_id) != 1L ||
        !is.null(dim(rule_id)) || is.na(rule_id) ||
        !grepl("\\Aapar[.]r(0[1-9]|1[0-9]|2[0-8])\\z", rule_id, perl = TRUE)) {
    .oba_apar_error("not_implemented", "/ruleId", "unknown APAR rule")
  }
  as.integer(sub("apar.r", "", rule_id, fixed = TRUE))
}

.oba_apar_description <- function(number) {
  symbols <- list(
    c("S", "M"), c("M", "R", "O"), c("h", "SP", "S"), "h",
    c("O", "SP"), c("S", "R"), c("S", "M"), c("O", "SP"), "O",
    c("O", "M"), c("S", "M"), c("S", "R"), c("c", "S", "SP"), "c", "O",
    c("S", "M"), c("S", "R"), c("M", "R", "O"), c("c", "S", "SP"), "c",
    c("c", "h", "d"), c("h", "c"), c("h", "d"), c("d", "c"),
    c("S", "SP"), c("M", "R", "O"), c("M", "R", "O"), character()
  )[[number]]
  roles <- c(
    S = "discharge_air_temperature", M = "mixed_air_temperature",
    O = "outdoor_air_intake_temperature", R = "return_air_temperature",
    SP = "discharge_air_temperature_setpoint", h = "heating_valve_position_command",
    c = "cooling_valve_position_command", d = "outdoor_air_intake_damper_position_command"
  )
  diagnostics <- c(
    S = "averagedSupplyAirTemperature", M = "averagedMixedAirTemperature",
    O = "averagedOutdoorAirTemperature", R = "averagedReturnAirTemperature",
    SP = "averagedSupplyAirTemperatureSetpoint", h = "averagedHeatingCommand",
    c = "averagedCoolingCommand", d = "averagedMixingCommand"
  )
  modes <- if (number <= 4L) {
    1
  } else if (number <= 7L) {
    2
  } else if (number <= 14L) {
    3
  } else if (number <= 20L) {
    4
  } else if (number <= 24L) {
    5
  } else {
    1:5
  }
  list(
    number = number, symbols = symbols, roles = roles[symbols],
    diagnostics = diagnostics[symbols], modes = modes,
    changeover = number %in% c(9L, 15L)
  )
}

.oba_apar_contract <- function(rule_id, params) {
  number <- .oba_apar_selector(rule_id)
  card <- oba_describe(rule_id)
  if (!identical(card$pipeline$apar$policyId, "oba-apar-table-v1") ||
        !is.numeric(card$pipeline$apar$ruleNumber) || card$pipeline$apar$ruleNumber != number) {
    .oba_apar_config_error("/pipeline/apar", "card identity does not match APAR policy")
  }
  definitions <- card$parameters
  names(definitions) <- vapply(definitions, `[[`, "", "name")
  .oba_apar_object(params, names(definitions), character(), "/parameters")
  resolved <- lapply(definitions, function(definition) {
    x <- if (definition$name %in% names(params)) params[[definition$name]] else definition$default
    number <- .oba_apar_number(x)
    if (is.na(number) || number < definition$min || number > definition$max) {
      .oba_apar_config_error(paste0("/parameters/", .oba_pointer(definition$name)))
    }
    number
  })
  list(card = card, description = .oba_apar_description(number), parameters = resolved)
}

.oba_apar_tolerances <- function(value, parameters, path) {
  keys <- c("heating", "cooling", "mixing")
  .oba_apar_object(value, keys, keys, path)
  expected <- unlist(parameters[c("heatingTolerance", "coolingTolerance", "damperTolerance")],
    use.names = FALSE
  )
  actual <- vapply(keys, function(key) .oba_apar_number(value[[key]]), 0.0)
  for (i in seq_along(keys)) {
    if (is.na(actual[i]) || actual[i] < 0 || actual[i] >= 0.5 || actual[i] != expected[i]) {
      .oba_apar_config_error(paste0(path, "/", keys[i]), "classification tolerance mismatch")
    }
  }
  stats::setNames(as.list(actual), keys)
}

.oba_apar_endpoint <- function(value, path) {
  .oba_apar_object(value, c("constant", "column"), character(), path)
  if (length(value) != 1L) .oba_apar_config_error(path, "exactly one endpoint source is required")
  if ("column" %in% names(value)) {
    return(list(column = .oba_apar_text(value$column, paste0(path, "/column"))))
  }
  number <- .oba_apar_number(value$constant)
  if (is.na(number) || number < 0 || number >= 100) .oba_apar_config_error(path)
  list(constant = number)
}

.oba_apar_command_binding <- function(value, path, required = character()) {
  columns <- c("heatingColumn", "coolingColumn", "mixingColumn")
  .oba_apar_object(value, c(columns, "minimumMixingCommand"), required, path)
  result <- value
  for (name in intersect(columns, names(value))) {
    result[[name]] <- .oba_apar_text(value[[name]], paste0(path, "/", name))
  }
  if ("minimumMixingCommand" %in% names(value)) {
    result$minimumMixingCommand <- .oba_apar_endpoint(
      value$minimumMixingCommand,
      paste0(path, "/minimumMixingCommand")
    )
  }
  result
}
