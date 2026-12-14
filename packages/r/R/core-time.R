.oba_expand <- function(frame, card, p) {
  times <- as.numeric(frame$timestamp_utc)
  mode <- card$pipeline$modeChangeSuppression
  test <- card$pipeline$testMode
  if (!is.null(mode)) {
    role <- mode$lastChangedRole
    changed <- frame[[role]]
    changed[!is.na(changed) & changed > times] <- NA_real_
    data.table::set(frame, j = role, value = changed)
  }
  rows <- integer()
  expanded <- numeric()
  originals <- integer()
  deadlines <- numeric()
  if (!is.null(test) && p[[test$startedAtParameter]] >= 0) {
    start <- p[[test$startedAtParameter]]
    deadlines <- c(start, start + p[[test$durationParameter]])
  }
  for (i in seq_along(times)) {
    originals <- c(originals, length(rows) + 1L)
    rows <- c(rows, i)
    expanded <- c(expanded, times[i])
    if (i == length(times) || times[i + 1L] - times[i] > p$maxGapSeconds) next
    events <- deadlines
    if (!is.null(mode) && !is.na(frame[[mode$lastChangedRole]][i])) {
      events <- c(events, frame[[mode$lastChangedRole]][i] + p[[mode$secondsParameter]])
    }
    events <- sort(unique(events[events > times[i] & events < times[i + 1L]]))
    rows <- c(rows, rep(i, length(events)))
    expanded <- c(expanded, events)
  }
  list(frame = frame[rows, ], times = expanded, originals = originals)
}

.oba_durations <- function(times, gap) {
  if (!length(times)) {
    return(numeric())
  }
  delta <- diff(times)
  c(ifelse(delta <= gap, delta, 0), 0)
}

.oba_mean <- function(times, values, now, window) {
  if (!length(times)) {
    return(NA_real_)
  }
  if (window == 0) {
    return(utils::tail(values, 1))
  }
  left <- now - window
  if (times[1] > left) {
    return(NA_real_)
  }
  if (length(times) < 2L) {
    return(NA_real_)
  }
  overlap <- pmax(0, pmin(now, times[-1]) - pmax(left, times[-length(times)]))
  sum(overlap * values[-length(values)]) / window
}

.oba_values <- function(times, values, now, window) {
  left <- now - window
  if (!length(times) || times[1] > left) {
    return(NULL)
  }
  anchor <- max(which(times <= left))
  values[seq.int(anchor, length(values))]
}

.oba_summary <- function(proofs, durations, confirmed, floor) {
  active <- sum(durations[!is.na(proofs) & proofs])
  covered <- sum(durations[!is.na(confirmed)])
  fault <- sum(durations[!is.na(confirmed) & confirmed])
  reason <- NULL
  status <- "not_assessed"
  if (!length(proofs)) {
    reason <- "no_data"
  } else if (all(!is.na(proofs) & !proofs)) {
    status <- "not_applicable"
    reason <- "equipment_off"
  } else if (active == 0) {
    reason <- "no_active_time"
  } else if (covered == 0) {
    reason <- "no_coverage"
  } else if (covered / active < floor) {
    reason <- "insufficient_coverage"
    fault <- 0
  } else {
    status <- if (fault > 0) "fault" else "pass"
  }
  list(
    status = status, reason = reason, faultSeconds = fault,
    coveredSeconds = covered, activeSeconds = active
  )
}
