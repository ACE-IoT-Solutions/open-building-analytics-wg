# SUM over source NUMERIC hold values preserves its scale and selected denominator.
.oba_econ_summary <- function(holds, active, confirmed, suppressed) {
  zero <- .oba_source_num_parse("0.0")
  values <- lapply(holds, function(ticks) {
    if (ticks == 0) zero else .oba_source_num(.oba_source_big_small(ticks), 6)
  })
  total <- function(mask) {
    result <- .oba_source_sum_numeric(lapply(seq_along(values), function(i) {
      if (mask[i]) values[[i]] else zero
    }))
    if (is.null(result)) zero else result
  }
  covered <- total(rep(TRUE, length(holds)))
  activity <- total(active)
  fault <- total(confirmed)
  covered_ticks <- .oba_source_sum_ticks(holds)
  active_ticks <- .oba_source_sum_ticks(holds, active)
  fault_ticks <- .oba_source_sum_ticks(holds, confirmed)
  source <- NULL
  if (length(holds)) {
    if (suppressed) {
      source <- list(
        faultHours = NULL, coveredHours = "0.0", activeHours = "0.0",
        faultPercent = NULL
      )
    } else {
      hour <- .oba_source_num_parse("3600.0")
      percent <- if (activity$c$s != 0) {
        .oba_source_num_mul(.oba_source_num_parse("100.0"), fault)
      } else {
        zero
      }
      if (activity$c$s != 0) percent <- .oba_source_num_div(percent, activity)
      source <- list(
        faultHours = .oba_source_num_text(.oba_source_num_div(fault, hour)),
        coveredHours = .oba_source_num_text(.oba_source_num_div(covered, hour)),
        activeHours = .oba_source_num_text(.oba_source_num_div(activity, hour)),
        faultPercent = .oba_source_num_text(percent)
      )
    }
  }
  if (suppressed) covered_ticks <- active_ticks <- fault_ticks <- .oba_source_big("0")
  status <- "not_assessed"
  reason <- if (!length(holds)) {
    "no_data"
  } else if (suppressed) {
    "source_no_run_proof"
  } else {
    "no_active_time"
  }
  if (length(holds) && !suppressed && active_ticks$s > 0) {
    status <- if (fault_ticks$s > 0) "fault" else "pass"
    reason <- NULL
  }
  list(summary = list(
    status = status, reason = reason,
    faultSeconds = .oba_source_seconds(fault_ticks),
    coveredSeconds = .oba_source_seconds(covered_ticks),
    activeSeconds = .oba_source_seconds(active_ticks)
  ), sourceSummary = source)
}
