# Original ECON SQL CASE precedence: proof, then startup, then the rule expression.
# Forward holds and confirmation use the separately qualified integer-microtick primitives.
.oba_econ_fold <- function(definition, history, parameters) {
  columns <- history$columns
  count <- length(history$ticks)
  rule <- definition$number
  p <- parameters$values
  predicate <- switch(rule,
    .oba_econ_predicate_1,
    .oba_econ_predicate_2,
    .oba_econ_predicate_3,
    .oba_econ_predicate_4,
    .oba_econ_predicate_5,
    .oba_econ_predicate_6
  )
  require <- p$require_run_proof >= 0.5
  raw <- active <- logical(count)
  consecutive <- 0
  any_status <- any_fan <- FALSE
  for (i in seq_len(count)) {
    row <- lapply(columns, function(values) values[i])
    status <- row$operating_status
    any_status <- any_status || !is.na(status)
    fan <- row$supply_fan_operating_status
    if (is.na(fan)) fan <- row$supply_fan_command
    any_fan <- any_fan || !is.na(fan)
    fan_on <- !is.na(fan) && fan > 0.05
    consecutive <- if (fan_on) consecutive + 1 else 0
    proof <- !require || (!is.na(status) && status > 0.05)
    active[i] <- proof && (rule == 2L || !is.na(fan))
    eligible <- proof && (rule == 2L || (fan_on && consecutive >= parameters$startup_rows))
    raw[i] <- eligible && predicate(row, p)
  }
  no_proof <- (require && !any_status) || (rule != 2L && !any_fan)
  intervals <- history$intervals
  confirmed <- .oba_source_confirm(raw, intervals$holds, intervals$gaps, parameters)
  summaries <- .oba_econ_summary(intervals$holds, active, confirmed, no_proof)
  list(
    profileId = .oba_econ_profile(), raw = as.list(raw), confirmed = as.list(confirmed),
    summary = summaries$summary, sourceSummary = summaries$sourceSummary
  )
}

.oba_econ_candidate <- function(
  definition, frame, params, economizer_binding,
  weather = NULL, lexical = FALSE
) {
  p <- .oba_econ_parameters(definition, params, lexical)
  # Do not force a weather promise for rules whose contract has no weather input.
  bound <- .oba_econ_binding(
    definition, economizer_binding,
    if (definition$number %in% c(3L, 6L)) NULL else weather, lexical
  )
  history <- .oba_econ_frame(frame, definition, bound, lexical)
  if (definition$number %in% c(3L, 6L)) {
    points <- if (is.null(weather)) {
      NULL
    } else {
      .oba_econ_frame(weather, definition, lexical = lexical)
    }
    history <- .oba_econ_fill_weather(history, .oba_econ_weather(points))
  }
  .oba_econ_fold(definition, history, p)
}
