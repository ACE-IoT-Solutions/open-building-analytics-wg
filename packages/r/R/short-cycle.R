# Whole-window signal selection precedes partial-duty cycles in original SQL.
.oba_short_cycle <- function(input) {
  columns <- input$columns
  count <- length(input$ticks)
  candidates <- columns[c(
    "boiler_operating_status", "compressor_operating_status",
    "chiller_operating_status"
  )]
  candidates[[4L]] <- ifelse(is.na(columns$chiller_electric_current), NA_real_,
    as.numeric(columns$chiller_electric_current > 5)
  )
  # Exact source-profile power is kW; canonical SI carriers adapt W explicitly.
  candidates[[5L]] <- ifelse(is.na(columns$chiller_electric_power), NA_real_,
    as.numeric(columns$chiller_electric_power > 1)
  )
  selected <- which(vapply(candidates, function(v) any(!is.na(v) & v > 0.05), FALSE))
  if (!length(selected)) selected <- which(vapply(candidates, function(v) any(!is.na(v)), FALSE))
  time <- .oba_sched_physical(input$ticks)
  raw <- logical(count)
  counted <- numeric(count)
  if (!length(selected)) {
    return(.oba_sched_response(input, list(
      fault_hours = NULL, covered_hours = 0,
      fault_pct = NULL, assessment = "no_run_status"
    ), raw, raw, time$holds, counted))
  }
  signal <- candidates[[selected[1L]]]
  indices <- which(!is.na(signal))
  values <- signal[indices]
  classes <- ifelse(values <= 0.05, 0L, ifelse(values >= 0.95, 2L, 1L))
  number <- length(indices)
  previous <- c(NA_integer_, head(classes, -1L))
  breaks <- logical(number)
  proof_holds <- numeric(number)
  next_off <- coarse <- logical(number)
  maximum <- .oba_source_big("3600000000")
  for (j in seq_len(number)) {
    breaks[j] <- j == 1L || .oba_source_big_cmp(.oba_source_big_sub(
      input$ticks[[indices[j]]], input$ticks[[indices[j - 1L]]]
    ), maximum) > 0
    if (j < number) {
      forward <- .oba_source_big_sub(input$ticks[[indices[j + 1L]]], input$ticks[[indices[j]]])
      supported <- .oba_source_big_cmp(forward, maximum) <= 0
      if (supported) proof_holds[j] <- as.double(.oba_source_big_text(forward))
      next_off[j] <- supported && classes[j + 1L] == 0L
      coarse[j] <- supported && .oba_source_big_cmp(forward, .oba_source_big("900000000")) > 0
    }
  }
  positive <- which(classes > 0L)
  starts <- shorts <- numeric(number)
  if (length(positive)) {
    run_start <- breaks[positive] | previous[positive] == 0L
    seen_rise <- !breaks[positive] & previous[positive] == 0L
    chain_start <- classes[positive] == 1L & (breaks[positive] | previous[positive] != 1L)
    chain <- cumsum(chain_start)
    closes <- logical(length(positive))
    for (group in unique(chain)) {
      members <- which(chain == group)
      at_start <- any(chain_start[members] & run_start[members])
      partial <- members[classes[positive[members]] == 1L]
      if (length(partial)) {
        closes[partial] <- (seq_along(partial) - 1L) %% 2L == if (at_start) 1L else 0L
      }
    }
    # Start a new cycle on a run-start or the positive row after a close.
    opens <- run_start | c(FALSE, head(closes, -1L))
    cycles <- cumsum(opens)
    starts[positive] <- as.numeric(opens & (!run_start | seen_rise))
    for (cycle in unique(cycles)) {
      members <- positive[cycles == cycle]
      on_seconds <- 0
      for (j in members) {
        duty <- min(max(signal[indices[j]], 0), 1)
        contribution <- .oba_source_op(duty, proof_holds[j] / 1000000, "*")
        on_seconds <- .oba_source_op(on_seconds, contribution, "+")
      }
      witnessed_start <- any(starts[members] == 1)
      witnessed_stop <- any(closes[cycles == cycle] | next_off[members])
      if (witnessed_start && witnessed_stop &&
            on_seconds < .oba_sched_float(input$parameters$min_on_seconds)) {
        shorts[tail(members, 1L)] <- 1
      }
    }
  }
  # Source RANGE3599.999s is inclusive, not a rounded hour.
  left <- 1L
  range <- .oba_source_big("3599999000")
  floor <- FALSE
  maximum_starts <- .oba_sched_float(input$parameters$max_starts_per_hour)
  minimum_shorts <- .oba_sched_float(input$parameters$min_short_cycles)
  for (j in seq_len(number)) {
    index <- indices[j]
    while (.oba_source_big_cmp(.oba_source_big_sub(
      input$ticks[[index]],
      input$ticks[[indices[left]]]
    ), range) > 0) {
      left <- left + 1L
    }
    window <- seq.int(left, j)
    raw[index] <- sum(starts[window]) > maximum_starts || sum(shorts[window]) >= minimum_shorts
    uncertain <- any(coarse[window])
    if (!uncertain || raw[index]) counted[index] <- time$holds[index]
    floor <- floor || (uncertain && raw[index] && counted[index] > 0)
  }
  summary <- .oba_sched_totals(counted, raw)
  if (.oba_sched_total(counted)$c$s <= 0) {
    summary["fault_hours"] <- list(NULL)
    summary["fault_pct"] <- list(NULL)
    summary$assessment <- "insufficient_trend"
  } else {
    summary$assessment <- if (floor) "coarse_floor" else "assessed"
  }
  .oba_sched_response(input, summary, raw, raw, time$holds, counted)
}
