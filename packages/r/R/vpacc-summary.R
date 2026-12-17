.oba_vp_diagnostics <- function(count) {
  list(
    diagnosticsVersion = "oba-vpacc-diagnostics-v1",
    error = vector("list", count), normalizedScore = vector("list", count),
    upperCusum = as.list(rep(0, count)), lowerCusum = as.list(rep(0, count)),
    rowReason = vector("list", count), resetReasons = rep(list(list()), count),
    occupiedState = rep(list("unknown"), count),
    occupiedElapsedMicroseconds = vector("list", count),
    upperCrossing = as.list(rep(FALSE, count)), lowerCrossing = as.list(rep(FALSE, count)),
    upperPeak = 0, lowerPeak = 0, upperCrossingCount = 0, lowerCrossingCount = 0,
    unknownOccupancySeconds = 0, validSampleCount = 0
  )
}

.oba_vp_summary <- function(raw, diagnostics, steps, floor, available = TRUE) {
  count <- length(raw)
  held <- if (count > 1L) which(steps[-1L]) else integer()
  active <- covered <- fault <- unknown <- unoccupied <- 0
  unresolved <- character()
  for (i in held) {
    state <- diagnostics$occupiedState[[i]]
    if (state %in% c("warmup", "ready")) active <- active + 1
    if (state == "unknown") unknown <- unknown + 1
    if (state == "unoccupied") unoccupied <- unoccupied + 1
    value <- raw[[i]]
    if (!is.null(value)) {
      covered <- covered + 1
      if (value) fault <- fault + 1
    }
    reason <- diagnostics$rowReason[[i]]
    if (!is.null(reason)) unresolved <- union(unresolved, reason)
  }
  status <- "not_assessed"
  reason <- "no_active_time"
  if (!available) {
    status <- "not_applicable"
    reason <- "structural_unavailable"
  } else if (!count) {
    reason <- "no_data"
  } else if (fault > 0) {
    status <- "fault"
    reason <- NULL
  } else if (covered > 0) {
    if (covered / active >= floor) {
      status <- "pass"
      reason <- NULL
    } else {
      reason <- "insufficient_coverage"
    }
  } else {
    priority <- c(
      "unknown_occupancy", "arithmetic_unavailable", "missing_required_input",
      "input_ineligible", "occupied_warmup"
    )
    present <- priority[priority %in% unresolved]
    if (length(present)) {
      reason <- present[1L]
    } else if (active > 0) {
      reason <- "no_coverage"
    } else if (unoccupied > 0) {
      status <- "not_applicable"
      reason <- "unoccupied"
    }
  }
  # Each accepted held interval is exactly 60,000,000 integer ticks. Counting
  # intervals first and multiplying by 60 gives that exact ratio in one step;
  # counts are bounded by R vector length, safely below binary64 integer limits.
  list(
    summary = list(
      status = status, reason = reason, faultSeconds = fault * 60,
      coveredSeconds = covered * 60, activeSeconds = active * 60
    ),
    unknownSeconds = unknown * 60
  )
}

.oba_vp_unavailable <- function() {
  diagnostics <- .oba_vp_diagnostics(0L)
  summary <- .oba_vp_summary(list(), diagnostics, logical(), 0, FALSE)$summary
  list(
    policyId = .oba_vp_policy(), raw = list(), confirmed = list(),
    diagnostics = diagnostics, summary = summary
  )
}
