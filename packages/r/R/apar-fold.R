.oba_apar_diagnostic_names <- function(description) {
  sort(c(
    unname(description$diagnostics), "inputEligibility", "knownContextElapsedSeconds",
    "mode", "modeElapsedSeconds", "normalizedCoolingCommand", "normalizedHeatingCommand",
    "normalizedMixingCommand", "occupancyElapsedSeconds", "occupied", "trueElapsedSeconds",
    "unrepresentableArithmetic", if (description$number == 28L) "transitionCount"
  ), method = "radix")
}

.oba_apar_input_eligibility <- function(number, banks, parameters) {
  if (!number %in% c(2L, 18L)) {
    return(list(eligible = TRUE, arithmetic = FALSE))
  }
  if (is.na(banks[["R"]]) || is.na(banks[["O"]])) {
    return(list(eligible = NA, arithmetic = FALSE))
  }
  tryCatch(
    {
      eligible <- abs(.oba_apar_sub(banks[["R"]], banks[["O"]])) >=
        parameters$minimumTemperatureDifference &&
        .oba_apar_sub(banks[["O"]], banks[["R"]]) != 0
      list(eligible = eligible, arithmetic = FALSE)
    },
    oba_apar_arithmetic = function(error) list(eligible = NA, arithmetic = TRUE)
  )
}

.oba_apar_fold <- function(input, binding, contract) {
  description <- contract$description
  p <- contract$parameters
  times <- input$timestamps
  n <- length(times)
  raw <- confirmed <- rep(NA, n)
  reasons <- rep(NA_character_, n)
  occupied <- modes <- rep(NA_real_, n)
  diagnostics <- stats::setNames(lapply(
    .oba_apar_diagnostic_names(description),
    function(name) rep(NA_real_, n)
  ), .oba_apar_diagnostic_names(description))
  state <- .oba_apar_new_state(description)
  for (i in seq_along(times)) {
    now <- times[i]
    if (i > 1L && now - times[i - 1L] != 60) state <- .oba_apar_new_state(description)
    context <- .oba_apar_context(binding, input$columns, i)
    current <- .oba_apar_current(description, binding, input$columns, i)
    occupied[i] <- context$occupied
    modes[i] <- context$mode
    state <- .oba_apar_state_context(state, context, now, description)
    arithmetic <- FALSE
    comparison <- list(raw = NA, eligible = TRUE, arithmetic = FALSE)
    eligibility <- list(
      eligible = if (description$number %in% c(2L, 18L)) NA else TRUE,
      arithmetic = FALSE
    )
    transitions <- NA_real_
    if (!is.na(context$mode)) {
      updated <- .oba_apar_update_banks(state, current$values, p$smoothingWeight)
      state <- updated$state
      arithmetic <- updated$arithmetic
      eligibility <- .oba_apar_input_eligibility(description$number, state$banks, p)
      arithmetic <- arithmetic || eligibility$arithmetic
      processed <- state$banks
      if (description$changeover) processed <- c(processed, co = current$values[["co"]])
      if (now - state$known_since >= 3600) transitions <- as.double(length(state$changes))
      comparison_ready <- context$mode %in% description$modes &&
        now - state$occupied_since >= p$occupancyDelaySeconds &&
        (if (description$number == 28L) {
          now - state$known_since >= 3600
        } else {
          now - state$mode_since >= p$modeDelaySeconds
        })
      if (comparison_ready && !anyNA(current$values) && !anyNA(processed) &&
            (description$number != 28L || !is.na(transitions))) {
        comparison <- .oba_apar_predicate(description$number, processed, p, transitions)
        arithmetic <- arithmetic || comparison$arithmetic
      }
    }
    reason <- .oba_apar_gate_reason(
      context, description, current$values, state, now,
      p, comparison, arithmetic
    )
    if (is.null(reason)) raw[i] <- comparison$raw else reasons[i] <- reason
    confirmation <- .oba_apar_confirm(state, raw[i], now, description$number, p$ruleDelaySeconds)
    state <- confirmation$state
    confirmed[i] <- confirmation$confirmed
    diagnostics$occupied[i] <- context$occupied
    diagnostics$mode[i] <- context$mode
    diagnostics$occupancyElapsedSeconds[i] <- .oba_apar_elapsed(now, state$occupied_since)
    diagnostics$modeElapsedSeconds[i] <- .oba_apar_elapsed(now, state$mode_since)
    diagnostics$knownContextElapsedSeconds[i] <- .oba_apar_elapsed(now, state$known_since)
    diagnostics$trueElapsedSeconds[i] <- confirmation$elapsed
    diagnostics$inputEligibility[i] <- as.double(eligibility$eligible)
    diagnostics$unrepresentableArithmetic[i] <- as.double(arithmetic)
    if (description$number == 28L) diagnostics$transitionCount[i] <- transitions
    for (symbol in description$symbols) {
      diagnostics[[description$diagnostics[[symbol]]]][i] <- state$banks[[symbol]]
    }
    normalized_names <- c(
      h = "normalizedHeatingCommand", c = "normalizedCoolingCommand",
      d = "normalizedMixingCommand"
    )
    if (!is.na(context$occupied) && context$occupied == 1 && !is.na(context$mode)) {
      merged_normalized <- current$normalized
      for (symbol in intersect(names(context$normalized), names(merged_normalized))) {
        merged_normalized[[symbol]] <- context$normalized[[symbol]]
      }
      for (symbol in intersect(names(merged_normalized), names(normalized_names))) {
        diagnostics[[normalized_names[[symbol]]]][i] <- merged_normalized[[symbol]]
      }
    }
  }
  list(
    raw = raw, confirmed = confirmed, diagnostics = diagnostics,
    timeline = list(timestamps = times, raw = raw, confirmed = confirmed),
    summary = .oba_apar_summary(times, occupied, modes, description$modes, raw, confirmed, reasons)
  )
}

.oba_apar_evaluate <- function(rule_id, inputs, binding, params = list()) {
  contract <- .oba_apar_contract(rule_id, params)
  binding <- .oba_apar_binding(binding, contract)
  input <- .oba_apar_input(inputs, binding, contract$description)
  .oba_apar_fold(input, binding, contract)
}
