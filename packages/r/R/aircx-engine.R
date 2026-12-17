.oba_ac_push <- function(state, field, value) {
  if (!is.null(value)) {
    items <- state[[field]]
    items[length(items) + 1L] <- list(value)
    state[[field]] <- items
  }
  invisible(NULL)
}

.oba_ac_observation <- function(row, parent, daily) {
  list(
    timestampMicros = row$clock$tickText, localDate = row$clock$date, proof = parent$proof,
    parentEligibility = parent$state,
    collectionEligibility = if (parent$state == "eligible") "collecting" else parent$state,
    dailyEligibility = if (daily) parent$state else NULL, reason = parent$reason,
    unavailableCohortIds = parent$unavailable, sensorQualification = NULL,
    sensorLatches = NULL, sensorPassAtMicros = NULL
  )
}

.oba_ac_run <- function(rows, config, parameters, spec) {
  state <- new.env(parent = emptyenv())
  state$completed <- list()
  state$aborted <- list()
  state$observations <- list()
  state$bank <- .oba_ac_collector(spec$collectorIds[[1L]])
  state$sensors <- if (config$group == "economizer") .oba_ac_sensors() else NULL
  state$day <- NULL
  previous <- NULL
  daily <- spec$resultKind == "local-date"
  for (row in rows) {
    gap <- !is.null(previous) && .oba_ac_duration(.oba_ac_span(previous, row$clock), 300) > 0
    if (daily && !is.null(state$day) && state$day$clock$date != row$clock$date) {
      .oba_ac_push(state, "completed", .oba_ac_day_close(
        state$day, row$clock, gap, config,
        parameters$wire, spec
      ))
      state$day <- NULL
    }
    parent <- .oba_ac_parent(row, config, parameters$wire)
    observation <- .oba_ac_observation(row, parent, daily)
    if (daily) {
      if (is.null(state$day)) state$day <- .oba_ac_day(row$clock, spec$collectorIds[[1L]])
      accepted <- .oba_ac_day_add(
        state$day, row, parent, config, parameters$wire,
        parameters$associated, gap
      )
      observation$dailyEligibility <- accepted$state
      if (parent$state == "eligible" && accepted$state == "unknown") {
        observation$collectionEligibility <- "unknown"
        observation$reason <- if (identical(accepted$target$reason, "arithmetic_unavailable")) {
          "arithmetic_unavailable"
        } else {
          "missing_evidence"
        }
        associated <- parameters$associated[["target"]]
        target <- config$targets[[associated]]
        if (!isTRUE(target$absent)) observation$unavailableCohortIds <- list(target$id)
      }
      if (parent$state == "eligible" && config$id == "aircx.air.unoccupied-fan-operation" &&
            .oba_ac_occupied(row$clock, config$schedule)) {
        observation$dailyEligibility <- "excluded"
        observation$collectionEligibility <- "leaf_not_applicable"
        observation$reason <- "leaf_not_applicable"
      }
    } else if (config$group == "economizer") {
      observation <- .oba_ac_economizer_row(
        state, row, parent, observation, gap, config,
        parameters, spec
      )
    } else {
      observation <- .oba_ac_ordinary_row(
        state, row, parent, observation, gap, config,
        parameters, spec
      )
    }
    if (gap && !identical(
      observation$reason,
      "arithmetic_unavailable"
    )) {
      observation$reason <- "data_gap"
    }
    .oba_ac_push(state, "observations", observation)
    previous <- row$clock
  }
  pending <- list()
  if (daily && !is.null(state$day)) {
    pending <- list(.oba_ac_day_pending(state$day, config))
  } else if (!daily) {
    if (!is.null(state$sensors)) {
      for (name in c("mixing", "fullyOpen")) {
        bank <- state$sensors[[name]]
        record <- if (name == "mixing") {
          .oba_ac_pending(
            bank, parameters$wire$mixingWindowSeconds,
            parameters$wire$mixingMinimumSamples
          )
        } else {
          .oba_ac_pending(bank)
        }
        if (!is.null(record)) pending[length(pending) + 1L] <- list(record)
      }
    }
    if (config$id != "aircx.econ.temperature-sensor-inconsistency") {
      retained <- config$group == "economizer"
      record <- .oba_ac_pending(
        state$bank,
        if (retained) parameters$wire$analysisWindowSeconds else NULL,
        if (retained) parameters$wire$minimumSamples else NULL
      )
      if (!is.null(record)) pending[length(pending) + 1L] <- list(record)
    }
  }
  list(
    profileId = .oba_ac_profile(), conditionId = config$id, groupId = config$group,
    equipmentId = config$equipment, inputCount = length(rows), completedRecords =
      state$completed,
    observationEligibility = state$observations, pendingState = pending, abortedBanks =
      state$aborted,
    parameterEvidence = parameters$evidence
  )
}

.oba_ac_ordinary_row <- function(state, row, parent, observation, gap, config, parameters, spec) {
  bank <- state$bank
  if (gap) .oba_ac_push(state, "aborted", .oba_ac_interrupt(bank, row$clock, "data_gap"))
  reason <- if (parent$state != "eligible") {
    parent$reason
  } else if (parent$proof !=
               "on") {
    "proof_off"
  } else {
    NULL
  }
  if (!is.null(reason)) {
    .oba_ac_push(state, "aborted", .oba_ac_interrupt(bank, row$clock, reason))
    if (parent$state == "eligible") {
      observation$collectionEligibility <- "excluded"
      observation$reason <- reason
    }
    return(observation)
  }
  accepted <- .oba_ac_accept(row, parent, config, parameters$wire, parameters$associated)
  if (config$id == "aircx.hw.high-loop-pressure") {
    outdoor <- .oba_ac_cohort(config$cohorts$outdoorTemperature, row, config)
    if (is.null(outdoor$value)) {
      .oba_ac_push(state, "aborted", .oba_ac_interrupt(bank, row$clock, outdoor$reason))
      observation$collectionEligibility <- "unknown"
      observation$reason <- outdoor$reason
      observation$unavailableCohortIds <- list(config$cohorts$outdoorTemperature$id)
      return(observation)
    }
    accepted$means$outdoorTemperature <- outdoor$value
  }
  result <- .oba_ac_ordinary(bank, accepted, config, parameters$wire, spec)
  .oba_ac_push(state, "completed", result$record)
  if (result$warmup) {
    observation$collectionEligibility <- "warmup"
    observation$reason <- "warmup"
  }
  if (!is.null(result$record) && identical(result$record$reason, "arithmetic_unavailable")) {
    observation$reason <- "arithmetic_unavailable"
  }
  observation
}
