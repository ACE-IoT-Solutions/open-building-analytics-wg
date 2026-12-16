.oba_apar_new_state <- function(description) {
  list(
    occupied_since = NA_real_, mode_since = NA_real_, known_since = NA_real_,
    previous_mode = NA_real_, true_since = NA_real_, changes = numeric(),
    banks = stats::setNames(rep(NA_real_, length(description$symbols)), description$symbols)
  )
}

.oba_apar_state_context <- function(state, context, now, description) {
  if (is.na(context$occupied) || context$occupied == 0) {
    return(.oba_apar_new_state(description))
  }
  if (is.na(state$occupied_since)) state$occupied_since <- now
  if (is.na(context$mode)) {
    state$mode_since <- NA_real_
    state$known_since <- NA_real_
    state$previous_mode <- NA_real_
    state$true_since <- NA_real_
    state$changes <- numeric()
    state$banks[] <- NA_real_
    return(state)
  }
  if (is.na(state$previous_mode)) {
    state$mode_since <- now
    state$known_since <- now
  } else if (context$mode != state$previous_mode) {
    state$mode_since <- now
    state$true_since <- NA_real_
    state$banks[] <- NA_real_
    state$changes <- c(state$changes, now)
  }
  state$previous_mode <- context$mode
  state$changes <- state$changes[state$changes > now - 3600]
  state
}

.oba_apar_update_banks <- function(state, current, weight) {
  arithmetic <- FALSE
  for (symbol in names(state$banks)) {
    value <- current[[symbol]]
    previous <- state$banks[[symbol]]
    if (is.na(value)) {
      state$banks[[symbol]] <- NA_real_
    } else if (is.na(previous)) {
      state$banks[[symbol]] <- value
    } else {
      next_value <- tryCatch(.oba_apar_add(
        .oba_apar_mul(weight, value),
        .oba_apar_mul(1 - weight, previous)
      ), oba_apar_arithmetic = function(error) NA_real_)
      if (is.na(next_value)) arithmetic <- TRUE
      state$banks[[symbol]] <- next_value
    }
  }
  list(state = state, arithmetic = arithmetic)
}

.oba_apar_elapsed <- function(now, baseline) {
  if (is.na(baseline)) NA_real_ else now - baseline
}

.oba_apar_gate_reason <- function(context, description, current, state, now,
                                  parameters, comparison, arithmetic) {
  if (is.na(context$occupied)) {
    return("unknown_occupancy")
  }
  if (context$occupied == 0) {
    return("unoccupied")
  }
  if (is.na(context$mode)) {
    return("unknown_context")
  }
  if (!context$mode %in% description$modes) {
    return("unsupported_operating_mode")
  }
  if (arithmetic) {
    return("unrepresentable_arithmetic")
  }
  if (anyNA(current)) {
    return("missing_required_input")
  }
  if (!comparison$eligible) {
    return("input_ineligible")
  }
  if (now - state$occupied_since < parameters$occupancyDelaySeconds) {
    return("occupancy_delay")
  }
  if (description$number == 28L) {
    if (now - state$known_since < 3600) {
      return("transition_window_warmup")
    }
  } else if (now - state$mode_since < parameters$modeDelaySeconds) {
    return("mode_delay")
  }
  NULL
}

.oba_apar_confirm <- function(state, raw, now, number, delay) {
  if (number == 28L) {
    state$true_since <- NA_real_
    return(list(state = state, confirmed = raw, elapsed = NA_real_))
  }
  if (is.na(raw)) {
    state$true_since <- NA_real_
    return(list(state = state, confirmed = NA, elapsed = NA_real_))
  }
  if (!raw) {
    state$true_since <- NA_real_
    return(list(state = state, confirmed = FALSE, elapsed = 0))
  }
  if (is.na(state$true_since)) state$true_since <- now
  elapsed <- now - state$true_since
  list(state = state, confirmed = elapsed >= delay, elapsed = elapsed)
}
