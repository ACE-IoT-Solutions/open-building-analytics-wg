.oba_ac_metric <- function(value, unit) {
  list(state = "available", value = value, wireHex = .oba_ac_hex(value), unit = unit)
}

.oba_ac_unmeasured <- function(unit, reason, state = "not_evaluated") {
  list(state = state, reason = reason, unit = unit)
}

.oba_ac_component <- function(id, value = NULL, reason = NULL, state = "not_evaluated") {
  if (!is.null(value)) state <- if (value) "known_true" else "known_false"
  list(id = id, state = state, reason = reason)
}

.oba_ac_record <- function(spec, rows, emitted, collector = NULL, reason = NULL) {
  if (is.null(collector)) collector <- spec$collectorIds[[1L]]
  metrics <- .oba_ac_empty_object()
  for (name in names(spec$sourceUnitMetrics)) {
    metrics[name] <- list(.oba_ac_unmeasured(spec$sourceUnitMetrics[[name]], reason))
  }
  components <- lapply(spec$namedComponentOrder, .oba_ac_component, reason = reason)
  companions <- lapply(spec$companionOrder, function(id) {
    list(id = id, state = "not_evaluated", reason = reason, metrics = .oba_ac_empty_object())
  })
  list(
    collectorId = collector, kind = spec$resultKind, bounds = .oba_ac_bounds(rows),
    emittedAtMicros = emitted$tickText, status = "not_assessed", reason = reason,
    calendar = NULL, metrics = metrics, components = components, companions = companions,
    hourlyObservations = list()
  )
}

.oba_ac_diagnosis <- function(spec, rows, emitted, parameters, config, leaf = NULL) {
  record <- .oba_ac_record(spec, rows, emitted, reason = "short_circuit")
  state <- new.env(parent = emptyenv())
  state$record <- record
  state$component <- 1L
  metric <- function(name, calculation, component = NULL) {
    if (!is.null(component)) state$component <- component
    unit <- spec$sourceUnitMetrics[[name]]
    value <- tryCatch(force(calculation), oba_aircx_arithmetic = function(error) {
      state$record$metrics[name] <- list(.oba_ac_unmeasured(
        unit, "arithmetic_unavailable",
        "unavailable"
      ))
      stop(error)
    })
    state$record$metrics[name] <- list(.oba_ac_metric(value, unit))
    value
  }
  test <- function(value) {
    index <- state$component
    state$record$components[index] <-
      list(.oba_ac_component(spec$namedComponentOrder[[index]], value))
    state$component <- index + 1L
    value
  }
  values <- function(role) vapply(rows, function(row) row$means[[role]], 0)
  if (is.null(leaf)) {
    leaf <- function() {
      .oba_ac_leaf(
        config$id, parameters, values, metric,
        test
      )
    }
  } else {
    selected_leaf <- leaf
    leaf <- function() selected_leaf(parameters, values, metric, test)
  }
  outcome <- tryCatch(leaf(),
    oba_aircx_unreliable = function(error) NA,
    oba_aircx_arithmetic = function(error) NULL
  )
  if (is.null(outcome)) {
    state$record$status <- "not_assessed"
    state$record$reason <- "arithmetic_unavailable"
    index <- state$component
    if (index <= length(state$record$components)) {
      state$record$components[index] <- list(.oba_ac_component(spec$namedComponentOrder[[index]],
        reason = "arithmetic_unavailable", state = "unavailable"
      ))
    }
  } else if (is.na(outcome)) {
    state$record$status <- "not_assessed"
    state$record$reason <- "unreliable_fraction"
  } else {
    state$record$status <- if (outcome) "fault" else "pass"
    state$record["reason"] <- list(NULL)
  }
  state$record$companions <- .oba_ac_tracking(rows, config, parameters, spec)
  state$record
}

.oba_ac_tracking <- function(rows, config, parameters, spec) {
  if (!length(spec$companionOrder)) {
    return(list())
  }
  id <- spec$companionOrder[[1L]]
  result <- list(
    id = id, state = "not_assessed", reason = "target_unavailable", metrics =
      .oba_ac_empty_object()
  )
  target <- config$targets[[.oba_ac_associated(config$id)[["target"]]]]
  if (isTRUE(target$absent)) {
    return(list(result))
  }
  reasons <- lapply(rows, function(row) row$target$reason)
  if (any(!vapply(reasons, is.null, FALSE))) {
    result$reason <- if (any(vapply(reasons, identical, FALSE, y = "arithmetic_unavailable"))) {
      "arithmetic_unavailable"
    } else {
      "missing_evidence"
    }
    return(list(result))
  }
  unit <- if (.oba_ac_character(target$unit, config$lexical) == "Pa") {
    if (config$group == "hot-water") "psi" else "inH2O"
  } else {
    "\u00b0F"
  }
  state <- new.env(parent = emptyenv())
  state$result <- result
  next_name <- "meanAbsoluteTargetDifference"
  tryCatch(
    {
      differences <- vapply(rows, function(row) {
        abs(.oba_ac_checked(row$target$value -
                              row$means[[.oba_ac_associated(config$id)[["measurement"]]]]))
      }, 0)
      difference <- .oba_ac_mean(differences)
      state$result$metrics$meanAbsoluteTargetDifference <- .oba_ac_metric(
        difference,
        if (unit == "\u00b0F") "\u00b0F difference" else unit
      )
      next_name <- "meanTarget"
      mean_target <- .oba_ac_mean(vapply(rows, function(row) row$target$value, 0))
      state$result$metrics$meanTarget <- .oba_ac_metric(mean_target, unit)
      next_name <- "trackingPercent"
      if (mean_target == 0) .oba_ac_arithmetic()
      percent <- .oba_ac_checked(.oba_ac_checked(difference / mean_target) * 100)
      state$result$metrics$trackingPercent <- .oba_ac_metric(percent, "%")
      state$result$state <- if (percent > parameters$trackingAllowance) "fault" else "pass"
      state$result["reason"] <- list(NULL)
    },
    oba_aircx_arithmetic = function(error) {
      metric_unit <- if (next_name == "trackingPercent") {
        "%"
      } else if (next_name == "meanTarget") {
        unit
      } else if (unit == "\u00b0F") {
        "\u00b0F difference"
      } else {
        unit
      }
      state$result$metrics[next_name] <- list(.oba_ac_unmeasured(
        metric_unit,
        "arithmetic_unavailable", "unavailable"
      ))
      state$result$reason <- "arithmetic_unavailable"
    }
  )
  list(state$result)
}
