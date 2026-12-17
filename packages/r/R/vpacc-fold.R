.oba_vp_fold <- function(id, frame, clock, registry, common, calibration, floor, lexical) {
  count <- frame$count
  raw <- vector("list", count)
  diagnostics <- .oba_vp_diagnostics(count)
  onset <- NULL
  upper <- lower <- 0
  upper_active <- lower_active <- FALSE
  occupied_column <- .oba_vp_get(frame$columns, registry$roles[["occupied"]], lexical)
  for (i in seq_len(count)) {
    resets <- character()
    reason <- NULL
    if (i > 1L && !clock$steps[i]) {
      resets <- "clock_gap"
      onset <- NULL
      upper <- lower <- 0
      upper_active <- lower_active <- FALSE
    }
    occupied <- .oba_vp_occupancy(occupied_column[[i]], common$occupancy, lexical)
    if (is.na(occupied) || !occupied) {
      onset <- NULL
      reason <- if (is.na(occupied)) "unknown_occupancy" else "unoccupied"
      diagnostics$occupiedState[[i]] <- if (is.na(occupied)) "unknown" else "unoccupied"
    } else {
      if (is.null(onset)) onset <- clock$ticks[[i]]
      elapsed <- .oba_vp_int_subtract(clock$ticks[[i]], onset)
      diagnostics$occupiedElapsedMicroseconds[[i]] <- .oba_vp_int_decimal(elapsed)
      ready <- .oba_vp_int_compare(elapsed, .oba_vp_int_small(3600000000)) >= 0
      diagnostics$occupiedState[[i]] <- if (ready) "ready" else "warmup"
      if (!ready) {
        reason <- "occupied_warmup"
      } else {
        sample <- .oba_vp_sample(
          id, frame$columns, registry$roles, i,
          calibration, upper, lower, lexical
        )
        diagnostics$error[i] <- list(sample$error)
        diagnostics$normalizedScore[i] <- list(sample$z)
        reason <- sample$reason
        if (sample$forced) {
          resets <- c(resets, "commanded_open_reset")
          upper <- lower <- 0
          upper_active <- lower_active <- FALSE
          raw[[i]] <- FALSE
        } else if (is.null(reason)) {
          upper <- sample$upper
          lower <- sample$lower
          next_upper <- upper > calibration$hPlus
          next_lower <- lower < -calibration$hMinus
          upper_crossing <- next_upper && !upper_active
          lower_crossing <- next_lower && !lower_active
          diagnostics$upperCrossing[[i]] <- upper_crossing
          diagnostics$lowerCrossing[[i]] <- lower_crossing
          diagnostics$upperCrossingCount <- diagnostics$upperCrossingCount +
            as.double(upper_crossing)
          diagnostics$lowerCrossingCount <- diagnostics$lowerCrossingCount +
            as.double(lower_crossing)
          diagnostics$upperPeak <- max(diagnostics$upperPeak, upper)
          diagnostics$lowerPeak <- min(diagnostics$lowerPeak, lower)
          upper_active <- next_upper
          lower_active <- next_lower
          raw[[i]] <- next_upper || next_lower
        }
      }
    }
    if (!is.null(reason)) {
      resets <- c(resets, reason)
      upper <- lower <- 0
      upper_active <- lower_active <- FALSE
    }
    diagnostics$upperCusum[[i]] <- upper
    diagnostics$lowerCusum[[i]] <- lower
    diagnostics$rowReason[i] <- list(reason)
    diagnostics$resetReasons[[i]] <- as.list(unique(resets))
    if (!is.null(raw[[i]])) diagnostics$validSampleCount <- diagnostics$validSampleCount + 1
  }
  held <- .oba_vp_summary(raw, diagnostics, clock$steps, floor)
  diagnostics$unknownOccupancySeconds <- held$unknownSeconds
  list(
    policyId = .oba_vp_policy(), raw = raw, confirmed = raw,
    diagnostics = diagnostics, summary = held$summary
  )
}

.oba_vp_evaluate <- function(rule_id, frame, binding, params = list(), lexical = FALSE) {
  .oba_vp_selector(rule_id)
  floor <- .oba_vp_params(params, lexical)
  registry <- .oba_vp_registry(rule_id)
  common <- .oba_vp_common(binding, rule_id, registry, lexical)
  if (!common$available) {
    return(.oba_vp_unavailable())
  }
  if (rule_id == "vpacc.reheat-differential") .oba_vp_thermal_pair(binding, lexical)
  .oba_vp_roles(binding, registry, lexical)
  calibration <- .oba_vp_calibration(binding, rule_id, registry, common, lexical)
  input <- .oba_vp_frame(frame, registry, common$hardware, lexical)
  clock <- .oba_vp_clock(input$timestamps, lexical)
  .oba_vp_fold(rule_id, input, clock, registry, common, calibration, floor, lexical)
}
