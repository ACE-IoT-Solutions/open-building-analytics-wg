# Independent held windows keep each measurement's holes separate.
.oba_window <- function(times, values, now, seconds) {
  if (seconds == 0) {
    return(utils::tail(values, 1L))
  }
  left <- now - seconds
  if (!length(times) || times[1L] > left || length(times) < 2L) {
    return(NA_real_)
  }
  n <- length(times)
  overlap <- pmax(0, pmin(now, times[-1L]) - pmax(left, times[-n]))
  selected <- which(overlap > 0)
  held <- values[selected]
  if (anyNA(held)) {
    return(NA_real_)
  }
  scale <- if (length(held)) max(abs(held)) else 0
  if (scale == 0) {
    return(0)
  }
  total <- 0
  ordinary <- scale <= (.Machine$double.xmax / 2) / seconds
  for (j in selected) {
    total <- total + if (ordinary) {
      values[j] * overlap[j]
    } else {
      (values[j] / scale) * (overlap[j] / seconds)
    }
  }
  if (ordinary) total / seconds else scale * max(-1, min(1, total))
}

.oba_stage_fold <- function(frame, config, kernel) {
  expanded <- .oba_expand(frame, config$card, config$p)
  rows <- expanded$frame
  times <- expanded$times
  durations <- .oba_durations(times, config$p$maxGapSeconds)
  n <- length(times)
  roles <- names(rows)[names(rows) != "timestamp_utc"]
  columns <- as.matrix(rows[, roles, with = FALSE])
  windows <- config$windows
  window_roles <- vapply(windows, `[[`, "", "role")
  role_index <- match(window_roles, roles)
  required <- match(config$required, roles)
  fan_index <- match(config$fan, roles)
  gate_index <- if (is.null(config$gate)) integer() else match(config$gate$role, roles)
  mode <- config$card$pipeline$modeChangeSuppression
  test <- config$card$pipeline$testMode
  mode_index <- if (is.null(mode)) integer() else match(mode$lastChangedRole, roles)
  raw <- confirmed <- proofs <- rep(NA, n)
  names <- c(vapply(windows, `[[`, "", "diagnostic"), config$computed)
  if (!is.null(mode)) names <- c(names, "modeSuppressed")
  if (!is.null(test)) names <- c(names, "testModeActive")
  diagnostics <- stats::setNames(lapply(names, function(x) rep(NA_real_, n)), names)
  bank_times <- bank_values <- lapply(windows, function(x) numeric())
  activation <- streak <- NA_real_
  active <- covered <- fault <- unknown_proof <- 0
  any_running <- FALSE
  all_unsupported <- TRUE
  for (i in seq_along(times)) {
    now <- times[i]
    current <- columns[i, ]
    proof_value <- current[fan_index]
    invalid_command <- !is.na(proof_value) && (proof_value < 0 || proof_value > 100)
    if (config$fan_source == "command" && invalid_command) {
      proof_value <- NA_real_
    }
    proof <- proof_value > config$threshold
    proofs[i] <- proof
    supported <- TRUE
    if (length(gate_index)) {
      state <- current[gate_index]
      supported <- if (is.na(state) || !state %in% 1:5) NA else state %in% config$gate$allowed
    }
    broken <- i > 1L && now - times[i - 1L] > config$p$maxGapSeconds
    if (broken || !isTRUE(proof)) {
      bank_times <- bank_values <- lapply(windows, function(x) numeric())
      activation <- streak <- NA_real_
    }
    if (isTRUE(proof) && is.na(activation)) activation <- now
    testing <- !is.null(test) && config$p[[test$startedAtParameter]] >= 0 &&
      now >= config$p[[test$startedAtParameter]] &&
      now < config$p[[test$startedAtParameter]] + config$p[[test$durationParameter]]
    suppressed <- FALSE
    if (length(mode_index)) {
      changed <- current[mode_index]
      suppressed <- if (is.na(changed)) NA else now - changed < config$p[[mode$secondsParameter]]
      diagnostics$modeSuppressed[i] <- as.double(suppressed)
    }
    if (!is.null(test)) diagnostics$testModeActive[i] <- as.double(testing)
    processed <- current
    means <- rep(NA_real_, length(windows))
    for (j in seq_along(windows)) {
      if (isTRUE(proof)) {
        bank_times[[j]] <- c(bank_times[[j]], now)
        bank_values[[j]] <- c(bank_values[[j]], current[role_index[j]])
        left <- now - windows[[j]]$seconds
        keep <- max(c(1L, which(bank_times[[j]] <= left)))
        bank_times[[j]] <- bank_times[[j]][seq.int(keep, length(bank_times[[j]]))]
        bank_values[[j]] <- bank_values[[j]][seq.int(keep, length(bank_values[[j]]))]
        means[j] <- .oba_window(bank_times[[j]], bank_values[[j]], now, windows[[j]]$seconds)
      }
      processed[role_index[j]] <- means[j]
      diagnostics[[windows[[j]]$diagnostic]][i] <- means[j]
    }
    ready <- isTRUE(proof) && isTRUE(supported) && !is.na(activation) &&
      now - activation >= config$p$holdoffSeconds &&
      (testing || isFALSE(suppressed)) && !anyNA(current[required]) && !anyNA(means)
    if (ready) {
      result <- kernel(current, processed)
      raw[i] <- result$raw
      if (length(config$computed)) {
        if (!setequal(names(result$diagnostics), config$computed)) {
          stop("invalid kernel diagnostics")
        }
        for (name in config$computed) diagnostics[[name]][i] <- result$diagnostics[[name]]
      }
    }
    if (is.na(raw[i])) {
      streak <- NA_real_
    } else if (!raw[i]) {
      streak <- NA_real_
      confirmed[i] <- FALSE
    } else {
      if (is.na(streak)) streak <- now
      confirmed[i] <- now - streak >= if (testing) 0 else config$p$confirmationSeconds
    }
    dt <- durations[i]
    if (dt > 0 && isTRUE(proof)) {
      any_running <- TRUE
      all_unsupported <- all_unsupported && isFALSE(supported)
      if (!isFALSE(supported)) active <- active + dt
    }
    if (is.na(proof)) unknown_proof <- unknown_proof + dt
    if (!is.na(raw[i])) covered <- covered + dt
    if (isTRUE(confirmed[i])) fault <- fault + dt
  }
  summary <- .oba_summary(proofs, durations, confirmed, config$p$coverageFloor)
  summary$activeSeconds <- active
  summary$coveredSeconds <- covered
  summary$faultSeconds <- fault
  if (any_running && all_unsupported && unknown_proof == 0) {
    summary$status <- "not_applicable"
    summary$reason <- "operating_state_not_applicable"
    summary$faultSeconds <- 0
  } else {
    summary <- .oba_stage_summary(proofs, active, covered, fault, config$p$coverageFloor)
  }
  originals <- expanded$originals
  output <- data.frame(
    timestamp_utc = frame$timestamp_utc, raw = raw[originals],
    confirmed = confirmed[originals]
  )
  attr(output, "summary") <- summary
  attr(output, "diagnostics") <- lapply(diagnostics, `[`, originals)
  attr(output, "timeline") <- list(timestamps = times, raw = raw, confirmed = confirmed)
  output
}

.oba_stage_summary <- function(proofs, active, covered, fault, floor) {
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
