.oba_ac_cohort <- function(cohort, row, config) {
  raw <- lapply(cohort$members, function(member) {
    .oba_ac_number(.oba_ac_get(row$values, member$column, config$lexical), config$lexical)
  })
  unit <- .oba_ac_character(cohort$unit, config$lexical)
  invalid <- !vapply(raw, is.finite, FALSE)
  if (unit == "%") {
    invalid <- invalid | vapply(raw, function(value) {
      is.finite(value) &&
        (value < 0 || value > 100)
    }, FALSE)
  }
  if (any(invalid)) {
    return(list(value = NULL, reason = "missing_evidence"))
  }
  tryCatch(
    {
      values <- vapply(raw, .oba_ac_forward, 0, unit = unit, group = config$group)
      list(value = .oba_ac_mean(values), reason = NULL, members = values)
    },
    oba_aircx_arithmetic = function(error) list(value = NULL, reason = "arithmetic_unavailable")
  )
}

.oba_ac_proof <- function(row, config, parameters) {
  cohort <- config$proof$cohort
  if (config$proof$kind == "mean-speed") {
    result <- .oba_ac_cohort(cohort, row, config)
    if (is.null(result$value)) {
      return(list(
        state = "unknown", reason =
          if (identical(result$reason, "arithmetic_unavailable")) result$reason else "proof_unknown"
      ))
    }
    return(list(state = if (result$value >
                              parameters$operationSpeedThreshold) {
      "on"
    } else {
      "off"
    }, reason = NULL))
  }
  unknown <- FALSE
  on <- FALSE
  for (member in cohort$members) {
    value <- .oba_ac_number(.oba_ac_get(row$values, member$column, config$lexical), config$lexical)
    if (!is.finite(value) || !(value %in% c(0, 1))) {
      unknown <- TRUE
    } else if (value == 1) {
      on <- TRUE
    }
  }
  list(
    state = if (on) "on" else if (unknown) "unknown" else "off",
    reason = if (!on && unknown) "proof_unknown" else NULL
  )
}

.oba_ac_parent <- function(row, config, parameters) {
  proof <- .oba_ac_proof(row, config, parameters)
  result <- list(
    proof = proof$state, state = "unknown", reason = proof$reason,
    unavailable = list(), means = list(), members = list()
  )
  if (proof$state == "unknown") {
    result$unavailable <- list(config$proof$cohort$id)
    return(result)
  }
  if (proof$state == "off" && config$group != "airside") {
    result$state <- "excluded"
    result$reason <- "proof_off"
    return(result)
  }
  failures <- character()
  for (role in config$globalRoles) {
    cohort <- config$cohorts[[role]]
    value <- .oba_ac_cohort(cohort, row, config)
    result$means[role] <- list(value$value)
    result$members[role] <- list(value$members)
    if (!is.null(value$reason)) {
      failures <- c(failures, value$reason)
      result$unavailable[length(result$unavailable) + 1L] <- list(cohort$id)
    }
  }
  if (length(failures)) {
    result$unavailable <- .oba_ac_sort_strings(result$unavailable)
    result$reason <- if ("arithmetic_unavailable" %in%
                           failures) {
      "arithmetic_unavailable"
    } else {
      "missing_evidence"
    }
    return(result)
  }
  means <- result$means
  inside <- TRUE
  if (config$group == "hot-water") {
    for (pair in list(
      c("loopPressure", "LoopPressure"), c(
        "supplyWaterTemperature",
        "SupplyWaterTemperature"
      ),
      c("returnWaterTemperature", "ReturnWaterTemperature")
    )) {
      value <- means[[pair[1L]]]
      inside <- inside && parameters[[paste0("minimum", pair[2L])]] < value &&
        value < parameters[[paste0("maximum", pair[2L])]]
    }
  } else if (config$group == "economizer") {
    for (pair in list(
      c("outdoorTemperature", "OutdoorTemperature"), c(
        "returnTemperature",
        "ReturnTemperature"
      ),
      c("mixedTemperature", "MixedTemperature")
    )) {
      value <- means[[pair[1L]]]
      inside <- inside && parameters[[paste0("minimum", pair[2L])]] < value &&
        value < parameters[[paste0("maximum", pair[2L])]]
    }
    if (inside) {
      separated <-
        tryCatch(
          abs(.oba_ac_checked(means$outdoorTemperature - means$returnTemperature)) >=
            parameters$minimumTemperatureSeparation,
          oba_aircx_arithmetic = function(error) NULL
        )
      if (is.null(separated)) {
        result$reason <- "arithmetic_unavailable"
        return(result)
      }
      inside <- separated
    }
  }
  result$state <- if (inside) "eligible" else "excluded"
  result$reason <- if (inside) NULL else "global_outside_envelope"
  result
}

.oba_ac_sort_strings <- function(values) {
  if (length(values) < 2L) {
    return(values)
  }
  # Explicit codepoint comparison avoids process collation and preserves owned NUL strings.
  for (i in seq.int(2L, length(values))) {
    value <- values[[i]]
    index <- i
    while (index > 1L && .oba_ac_string_compare(value, values[[index - 1L]]) < 0) {
      values[index] <- values[index - 1L]
      index <- index - 1L
    }
    values[index] <- list(value)
  }
  values
}

.oba_ac_target <- function(row, config, associated) {
  if (is.null(associated)) {
    return(list(value = NULL, reason = "target_unavailable"))
  }
  cohort <- config$targets[[associated[["target"]]]]
  if (isTRUE(cohort$absent)) {
    return(list(value = NULL, reason = "target_unavailable"))
  }
  .oba_ac_cohort(cohort, row, config)
}
