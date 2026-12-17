.oba_rt_fold <- function(input) {
  rows <- input$rows
  timeline <- vector("list", length(rows))
  summaries <- list()
  if (!length(rows)) {
    return(list(timeline = timeline, source_summary = summaries))
  }
  identities <- vapply(rows, function(row) row$identity, "")
  controls <- input$controls
  require <- controls$require_run_proof >= 0.5
  reset <- input$source == "RESET-1"
  confirmation <- .oba_source_literal(controls$confirm_min * 60)$numeric
  for (identity in unique(identities)) {
    members <- which(identities == identity)
    keys <- vapply(rows[members], function(row) .oba_econ_tick_key(row$tick), "")
    members <- members[order(keys, method = "radix")]
    partition <- rows[members]
    ticks <- lapply(partition, function(row) row$tick)
    time <- .oba_sched_physical(ticks)
    raw <- active <- logical(length(partition))
    all_run_missing <- all(vapply(partition, function(row) {
      is.na(row$values$operating_status)
    }, FALSE))
    all_fans_missing <- all(vapply(partition, function(row) {
      is.na(row$values$supply_fan_operating_status) && is.na(row$values$supply_fan_command)
    }, FALSE))
    skip <- (require && all_run_missing) || (reset && all_fans_missing)
    for (i in seq_along(partition)) {
      values <- partition[[i]]$values
      fan <- values$supply_fan_operating_status
      if (is.na(fan)) fan <- values$supply_fan_command
      run <- values$operating_status
      proven <- !is.na(run) && run > 0.05
      active[i] <- (!require || proven) && (!reset || !is.na(fan))
      if (!require || proven) {
        raw[i] <- if (reset) {
          .oba_reset_1(values, controls, fan)
        } else {
          .oba_trim_1(values, controls, fan)
        }
      }
    }
    confirmed <- .oba_source_confirm(raw, time$holds, time$gaps, list(confirmation = confirmation))
    streak <- .oba_source_big("0")
    for (i in seq_along(partition)) {
      if (i == 1L || raw[i] != raw[i - 1L] || time$gaps[i - 1L]) streak <- .oba_source_big("0")
      streak <- .oba_source_big_add(streak, .oba_source_big_small(time$holds[i]))
      row <- partition[[i]]
      timeline[[row$index]] <- list(
        equipment_id = row$equipment, timestamp_utc = row$timestamp,
        raw_fault = as.numeric(raw[i]), proof_active = as.numeric(active[i]),
        held_seconds = time$holds[i] / 1000000, gap_after = as.numeric(time$gaps[i]),
        streak_elapsed = .oba_source_seconds(streak), confirmed = as.numeric(confirmed[i])
      )
    }
    summaries[[length(summaries) + 1L]] <- .oba_rt_summary(
      partition[[1L]]$equipment,
      time$holds, active, confirmed, skip
    )
  }
  list(timeline = timeline, source_summary = summaries)
}
