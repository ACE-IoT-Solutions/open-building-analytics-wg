.oba_ac_sensors <- function() {
  state <- new.env(parent = emptyenv())
  state$mixing <- .oba_ac_collector("econ.sensor.mixing")
  state$fullyOpen <- .oba_ac_collector("econ.sensor.fully-open")
  state$latches <- list(mixing = FALSE, fullyOpen = FALSE)
  state$passes <- list(mixing = NULL, fullyOpen = NULL)
  state
}

.oba_ac_sensor_spec <- function(open) {
  if (open) {
    components <- "meanAbsoluteDifferenceAbove"
    metrics <- list(meanAbsoluteOutdoorMixedDifference = "\u00b0F difference")
  } else {
    components <- c(
      "outdoorMinusMixedAbove", "returnMinusMixedAbove",
      "mixedMinusOutdoorAbove", "mixedMinusReturnAbove"
    )
    metrics <- as.list(rep("\u00b0F difference", 4L))
    names(metrics) <- c(
      "meanOutdoorMinusMixed", "meanReturnMinusMixed",
      "meanMixedMinusOutdoor", "meanMixedMinusReturn"
    )
  }
  list(
    resultKind = "window", collectorIds =
      list(if (open) "econ.sensor.fully-open" else "econ.sensor.mixing"),
    namedComponentOrder = as.list(components), sourceUnitMetrics = metrics,
    companionOrder = list()
  )
}

.oba_ac_sensor_leaf <- function(open) {
  function(parameters, values, metric, test) {
    outdoor <- values("outdoorTemperature")
    mixed <- values("mixedTemperature")
    returning <- values("returnTemperature")
    difference <- function(first, second, absolute = FALSE) {
      paired <- vapply(seq_along(first), function(i) {
        value <- .oba_ac_checked(first[i] - second[i])
        if (absolute) abs(value) else value
      }, 0)
      .oba_ac_mean(paired)
    }
    if (open) {
      return(test(metric("meanAbsoluteOutdoorMixedDifference", difference(
        outdoor, mixed,
        TRUE
      )) > parameters$openAllowance))
    }
    first <- test(metric("meanOutdoorMinusMixed", difference(outdoor, mixed)) >
                    parameters$mixingAllowance)
    if (first && test(metric("meanReturnMinusMixed", difference(returning, mixed)) >
                        parameters$mixingAllowance)) {
      return(TRUE)
    }
    third <- metric("meanMixedMinusOutdoor", difference(mixed, outdoor), component = 3L)
    if (!test(third > parameters$mixingAllowance)) {
      return(FALSE)
    }
    test(metric("meanMixedMinusReturn", difference(mixed, returning)) > parameters$mixingAllowance)
  }
}

.oba_ac_sensor_result <- function(state, name, record, clock) {
  if (record$status == "fault") {
    state$latches[[name]] <- TRUE
    state$passes[name] <- list(NULL)
  } else if (record$status == "pass") {
    state$latches[[name]] <- FALSE
    state$passes[name] <- list(clock)
  }
  invisible(NULL)
}

.oba_ac_sensor_step <- function(state, row, config, parameters) {
  records <- list()
  for (name in c("mixing", "fullyOpen")) {
    previous <- state$passes[[name]]
    if (!is.null(previous) && .oba_ac_duration(.oba_ac_span(previous, row$clock), 3600) > 0) {
      state$passes[name] <- list(NULL)
    }
  }
  mixing <- state$mixing
  .oba_ac_append(mixing, row)
  reason <- if (.oba_ac_ready(
    mixing,
    parameters$mixingMaximumSpanSeconds
  )) {
    "maximum_span_exceeded"
  } else {
    NULL
  }
  if (!is.null(reason) || (.oba_ac_ready(mixing, parameters$mixingWindowSeconds) &&
                             length(mixing$rows) >= parameters$mixingMinimumSamples)) {
    spec <- .oba_ac_sensor_spec(FALSE)
    record <- if (is.null(reason)) {
      .oba_ac_diagnosis(
        spec, mixing$rows, row$clock, parameters, config,
        .oba_ac_sensor_leaf(FALSE)
      )
    } else {
      .oba_ac_record(spec, mixing$rows, row$clock, reason = reason)
    }
    records[length(records) + 1L] <- list(record)
    .oba_ac_sensor_result(state, "mixing", record, row$clock)
    mixing$rows <- list()
  }
  open <- state$fullyOpen
  is_open <- row$means$outdoorDamperCommand > parameters$fullyOpenDamperThreshold
  aborted <- NULL
  if (!is_open) {
    aborted <- .oba_ac_interrupt(open, row$clock, "leaf_not_applicable")
    state$passes["fullyOpen"] <- list(NULL)
  } else if (is.null(open$started)) {
    open$started <- row$clock
  } else if (.oba_ac_duration(
    .oba_ac_span(open$started, row$clock),
    parameters$openStabilizationSeconds
  ) >= 0) {
    .oba_ac_append(open, row)
    if (length(open$rows) > parameters$openMinimumSamplesExclusive) {
      record <- .oba_ac_diagnosis(
        .oba_ac_sensor_spec(TRUE), open$rows, row$clock,
        parameters, config, .oba_ac_sensor_leaf(TRUE)
      )
      records[length(records) + 1L] <- list(record)
      .oba_ac_sensor_result(state, "fullyOpen", record, row$clock)
      open$rows <- list()
      open$started <- NULL
    }
  }
  qualification <- if (any(unlist(state$latches))) {
    "blocked_problem"
  } else if (
             !is.null(state$passes$mixing) && (!is_open ||
                                                 !is.null(state$passes$fullyOpen))) {
    "qualified"
  } else {
    "unknown"
  }
  list(records = records, aborted = aborted, qualification = qualification)
}

.oba_ac_sensor_reset <- function(state, clock, reason) {
  aborted <- list()
  for (name in c("mixing", "fullyOpen")) {
    record <- .oba_ac_interrupt(state[[name]], clock, reason)
    if (!is.null(record)) aborted[length(aborted) + 1L] <- list(record)
    state$passes[name] <- list(NULL)
  }
  aborted
}
