apar_control_lookup <- function(name) get(name, envir = asNamespace("openbuildinganalytics"),
  inherits = FALSE)

apar_control_load <- function(root, relative) apar_control_lookup(".oba_apar_read_json")(
  file.path(root, "docs/evidence", relative))

apar_control_equal <- function(actual, expected, path) {
  fail <- function() stop(paste("independent APAR control mismatch", path), call. = FALSE)
  if (is.null(expected)) {
    if (!is.null(actual) && !(is.atomic(actual) && length(actual) == 1L && is.na(actual))) fail()
    return(invisible(TRUE))
  }
  if (is.list(expected)) {
    if (!is.list(actual)) actual <- as.list(actual)
    if (is.null(names(expected))) {
      if (!is.null(names(actual)) || length(actual) != length(expected)) fail()
      for (i in seq_along(expected)) {
        apar_control_equal(actual[[i]], expected[[i]], paste0(path, "/", i - 1L))
      }
    } else {
      if (!setequal(names(actual), names(expected))) fail()
      for (key in names(expected)) {
        apar_control_equal(actual[[key]], expected[[key]], paste0(path, "/", key))
      }
    }
  } else if (is.numeric(expected) && !is.logical(expected)) {
    if (!is.numeric(actual) || is.logical(actual) || length(actual) != 1L || !is.finite(actual) ||
        !identical(writeBin(as.double(actual), raw(), size = 8L, endian = "big"),
          writeBin(as.double(expected), raw(), size = 8L, endian = "big"))) fail()
  } else if (!identical(actual, expected)) fail()
  invisible(TRUE)
}

apar_control_series <- function(values) {
  result <- list()
  for (value in values) {
    if (is.list(value) && setequal(names(value), c("value", "count"))) {
      result <- c(result, rep(list(value$value), value$count))
    } else result <- c(result, list(value))
  }
  result
}

apar_control_times <- function(value) {
  if (is.list(value) && setequal(names(value), c("start", "step", "count"))) {
    return(as.list(value$start + value$step * (seq_len(value$count) - 1L)))
  }
  value
}

apar_control_binding <- function(tolerances = list(heating = .02, cooling = .02, mixing = .02)) {
  list(classifierId = "oba-apar-context-v1", equipmentId = "AHU-A",
    topology = "single-duct-hydronic-ahu", occupancyColumn = "occupied", tolerances = tolerances,
    commands = list(), mode = list(kind = "supplied", column = "mode", provenance = list(
      classifierId = "oba-apar-context-v1", policyId = "oba-apar-table-v1", tolerances = tolerances)))
}

apar_control_stage <- function(case, parameters, threshold = 5) {
  if (!is.null(case$parameters)) {
    for (name in names(case$parameters)) parameters[[name]] <- case$parameters[[name]]
  }
  allowed <- unlist(parameters$allowedModes)
  parameters$allowedModes <- NULL
  parameters$temperatureAllowance <- threshold
  contract <- apar_control_lookup(".oba_apar_contract")("apar.r25", parameters)
  contract$description$modes <- allowed
  binding <- apar_control_lookup(".oba_apar_binding")(apar_control_binding(), contract)
  temperature <- apar_control_series(case$temperature)
  inputs <- list(timestamps = apar_control_times(case$times), columns = list(
    occupied = apar_control_series(case$occupied), mode = apar_control_series(case$mode),
    discharge_air_temperature = temperature,
    discharge_air_temperature_setpoint = rep(list(0), length(temperature))))
  inputs <- apar_control_lookup(".oba_apar_input")(inputs, binding, contract$description)
  apar_control_lookup(".oba_apar_fold")(inputs, binding, contract)
}

apar_control_stage_expected <- function(actual, expected, id) {
  for (key in c("raw", "confirmed")) {
    apar_control_equal(actual[[key]], expected[[key]], paste(id, key, sep = "/"))
  }
  if ("mean" %in% names(expected)) {
    apar_control_equal(actual$diagnostics$averagedSupplyAirTemperature,
      expected$mean, paste0(id, "/mean"))
  }
  for (key in intersect(names(expected), names(actual$summary))) {
    apar_control_equal(actual$summary[[key]], expected[[key]], paste0(id, "/summary/", key))
  }
}
