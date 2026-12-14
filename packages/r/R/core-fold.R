.oba_fold <- function(id, frame, card, p) {
  expanded <- .oba_expand(frame, card, p)
  rows <- expanded$frame
  times <- expanded$times
  n <- length(times)
  durations <- .oba_durations(times, p$maxGapSeconds)
  required <- vapply(card$roles$required, `[[`, "", "name")
  raw <- confirmed <- proofs <- rep(NA, n)
  names <- switch(id,
    "g36.mzvav.fc01" = c("averagedPressure", "rawInstant"),
    "g36.mzvav.fc04" = "transitionCount",
    "oba.sensor.flatline" = "rollingRange"
  )
  mode <- card$pipeline$modeChangeSuppression
  test <- card$pipeline$testMode
  if (!is.null(test)) names <- c(names, "modeSuppressed", "testModeActive")
  diagnostics <- stats::setNames(lapply(names, function(x) rep(NA_real_, n)), names)
  history <- stats::setNames(lapply(required, function(x) numeric()), required)
  history_times <- numeric()
  activation <- streak <- NA_real_
  for (i in seq_along(times)) {
    now <- times[i]
    v <- vapply(required, function(role) rows[[role]][i], 0.0)
    proof <- v[["supply_fan_operating_status"]] > 0.05
    proofs[i] <- proof
    broken <- i > 1L && now - times[i - 1L] > p$maxGapSeconds
    if (broken || !isTRUE(proof)) activation <- NA_real_
    if (isTRUE(proof) && is.na(activation)) activation <- now
    valid <- isTRUE(proof) && !anyNA(v)
    if (broken || !valid) {
      history_times <- numeric()
      history <- lapply(history, function(x) numeric())
      streak <- NA_real_
    }
    testing <- !is.null(test) && p[[test$startedAtParameter]] >= 0 &&
      now >= p[[test$startedAtParameter]] &&
      now < p[[test$startedAtParameter]] + p[[test$durationParameter]]
    suppressed <- FALSE
    if (!is.null(test)) {
      changed <- v[[mode$lastChangedRole]]
      suppressed <- if (is.na(changed)) NA else now - changed < p[[mode$secondsParameter]]
      diagnostics$modeSuppressed[i] <- as.double(suppressed)
      diagnostics$testModeActive[i] <- as.double(testing)
    }
    if (valid) {
      history_times <- c(history_times, now)
      for (role in required) history[[role]] <- c(history[[role]], v[[role]])
      evaluated <- .oba_predicate(id, v, history_times, history, now, p)
      for (name in names(evaluated$diagnostics)) {
        diagnostics[[name]][i] <- evaluated$diagnostics[[name]]
      }
      if (now - activation >= p$holdoffSeconds && (testing || isFALSE(suppressed))) {
        raw[i] <- evaluated$raw
      }
    }
    if (is.na(raw[i])) {
      streak <- NA_real_
    } else if (!raw[i]) {
      confirmed[i] <- FALSE
      streak <- NA_real_
    } else {
      if (is.na(streak)) streak <- now
      confirmed[i] <- now - streak >= if (testing) 0 else p$confirmationSeconds
    }
  }
  original <- expanded$originals
  output <- data.frame(
    timestamp_utc = frame$timestamp_utc,
    raw = raw[original], confirmed = confirmed[original]
  )
  attr(output, "summary") <- .oba_summary(proofs, durations, confirmed, p$coverageFloor)
  attr(output, "diagnostics") <- lapply(diagnostics, `[`, original)
  attr(output, "timeline") <- list(timestamps = times, raw = raw, confirmed = confirmed)
  output
}
