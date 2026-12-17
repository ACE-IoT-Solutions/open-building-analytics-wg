.oba_ac_day <- function(clock, id) {
  state <- .oba_ac_collector(id)
  state$clock <- clock
  state$eligible <- list()
  state$targets <- numeric()
  state$flags <- character()
  if (.oba_ac_i_cmp(clock$tick, clock$midnight) != 0) state$flags <- "incomplete_day"
  state
}

.oba_ac_flags <- function(flags) {
  order <- c(
    "data_gap", "incomplete_day", "missing_evidence", "no_eligible_data",
    "insufficient_count"
  )
  as.list(order[order %in% flags])
}

.oba_ac_calendar <- function(day, config, flags) {
  list(
    localDate = day$clock$date, timezone = config$zone$name,
    startMidnightMicros = .oba_ac_i_decimal(day$clock$midnight),
    endMidnightMicros = .oba_ac_i_decimal(day$clock$end), qualityIssues = .oba_ac_flags(flags)
  )
}

.oba_ac_day_add <- function(day, row, parent, config, parameters, associated, gap) {
  if (gap && length(day$rows)) day$flags <- c(day$flags, "data_gap")
  .oba_ac_append(day, row)
  if (parent$state == "unknown") day$flags <- c(day$flags, "missing_evidence")
  if (parent$state != "eligible") {
    return(list(state = parent$state, target = NULL))
  }
  accepted <- .oba_ac_accept(row, parent, config, parameters, associated)
  day$eligible[length(day$eligible) + 1L] <- list(accepted)
  if (config$id == "aircx.air.unoccupied-fan-operation") {
    return(list(
      state = "eligible",
      target = NULL
    ))
  }
  target <- accepted$target
  if (is.null(target$value)) {
    day$flags <- c(day$flags, "missing_evidence")
    return(list(state = "unknown", target = target))
  }
  day$targets <- c(day$targets, target$value)
  list(state = "eligible", target = target)
}

.oba_ac_day_close <- function(day, clock, gap, config, parameters, spec) {
  flags <- day$flags
  if (gap) flags <- c(flags, "data_gap")
  if (!length(flags)) {
    if (!length(day$eligible)) {
      flags <- "no_eligible_data"
    } else if (length(day$eligible) <
                 parameters$minimumSamples ||
                 (config$id != "aircx.air.unoccupied-fan-operation" && length(day$targets) <
                    parameters$minimumSamples)) {
      flags <- "insufficient_count"
    }
  }
  quality <- .oba_ac_flags(flags)
  reason <- if (length(quality)) quality[[1L]] else NULL
  record <- .oba_ac_record(spec, day$rows, clock, reason = reason)
  record$calendar <- .oba_ac_calendar(day, config, flags)
  if (config$id == "aircx.air.unoccupied-fan-operation") {
    record <- .oba_ac_unoccupied(day, record, config, parameters, reason)
  } else {
    record$metrics$targetRange <- .oba_ac_unmeasured(
      spec$sourceUnitMetrics$targetRange,
      if (identical(
        reason,
        "no_eligible_data"
      )) {
        "no_eligible_data"
      } else {
        "target_unavailable"
      }, "unavailable"
    )
    if (length(day$targets)) {
      range <- tryCatch(
        .oba_ac_checked(
          .oba_ac_extreme(day$targets, TRUE) - .oba_ac_extreme(day$targets, FALSE)
        ),
        oba_aircx_arithmetic = function(error) NULL
      )
      if (is.null(range)) {
        record$metrics$targetRange <- .oba_ac_unmeasured(
          spec$sourceUnitMetrics$targetRange,
          "arithmetic_unavailable", "unavailable"
        )
        if (is.null(reason)) {
          reason <- "arithmetic_unavailable"
          record$reason <- reason
          record$components[[1L]] <- .oba_ac_component(spec$namedComponentOrder[[1L]],
            reason = reason, state = "unavailable"
          )
        }
      } else {
        record$metrics$targetRange <- .oba_ac_metric(range, spec$sourceUnitMetrics$targetRange)
        if (is.null(reason)) {
          threshold_name <- switch(config$id,
            `aircx.air.no-sat-target-reset` = "satResetAllowance",
            `aircx.air.no-pressure-target-reset` = "ductPressureResetAllowance",
            `aircx.hw.no-loop-pressure-target-reset` = "loopPressureResetAllowance",
            `aircx.hw.no-supply-water-target-reset` = "supplyWaterResetAllowance"
          )
          outcome <- if (config$id == "aircx.air.no-sat-target-reset") {
            range <=
              parameters[[threshold_name]]
          } else {
            range < parameters[[threshold_name]]
          }
          record$status <- if (outcome) "fault" else "pass"
          record$components[[1L]] <- .oba_ac_component(spec$namedComponentOrder[[1L]], outcome)
        }
      }
    }
  }
  record$metrics$parentEligibleCount <- .oba_ac_metric(as.double(length(day$eligible)), "count")
  if (config$id != "aircx.air.unoccupied-fan-operation") {
    record$metrics$targetEligibleCount <- .oba_ac_metric(as.double(length(day$targets)), "count")
  }
  record
}

.oba_ac_day_pending <- function(day, config) {
  flags <- c(day$flags, "incomplete_day")
  list(
    collectorId = day$id, kind = "local-date", bounds = .oba_ac_bounds(day$rows),
    reason = "incomplete_day",
    calendar = .oba_ac_calendar(day, config, flags), qualityIssues = .oba_ac_flags(flags)
  )
}
