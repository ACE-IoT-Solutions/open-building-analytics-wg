.oba_s6_summary <- function(holds, active, confirmed, no_proof, three) {
  summary <- list(
    status = "not_assessed", reason = "no_data",
    activeSeconds = 0, coveredSeconds = 0, faultSeconds = 0
  )
  if (!length(holds)) {
    return(list(summary = summary, sourceSummary = NULL))
  }
  zero <- .oba_source_num_parse("0.0")
  values <- lapply(holds, function(ticks) {
    if (ticks == 0) zero else .oba_source_num(.oba_source_big_small(ticks), 6)
  })
  total <- function(mask) {
    .oba_source_sum_numeric(lapply(seq_along(values), function(i) {
      if (mask[i]) values[[i]] else zero
    }))
  }
  covered <- total(rep(TRUE, length(holds)))
  activity <- total(active)
  fault <- total(confirmed)
  hour <- .oba_source_num_parse("3600.0")
  covered_ticks <- .oba_source_sum_ticks(holds)
  active_ticks <- .oba_source_sum_ticks(holds, active)
  fault_ticks <- .oba_source_sum_ticks(holds, confirmed)
  if (no_proof) {
    source <- list(
      faultHours = NULL, coveredHours = "0.0", activeHours = "0.0", faultPercent = NULL
    )
    covered_ticks <- active_ticks <- fault_ticks <- .oba_source_big("0")
    summary$reason <- "source_no_run_proof"
  } else {
    denominator <- if (three) covered else activity
    percentage <- if (denominator$c$s != 0) {
      .oba_source_num_text(.oba_source_num_div(
        .oba_source_num_mul(.oba_source_num_parse("100.0"), fault), denominator
      ))
    } else if (three) {
      NULL
    } else {
      "0.0"
    }
    source <- list(
      faultHours = .oba_source_num_text(.oba_source_num_div(fault, hour)),
      coveredHours = .oba_source_num_text(.oba_source_num_div(covered, hour)),
      faultPercent = percentage
    )
    if (!three) source$activeHours <- .oba_source_num_text(.oba_source_num_div(activity, hour))
    summary$reason <- if (active_ticks$s <= 0) "no_active_time" else NULL
    summary$status <- if (active_ticks$s <= 0) {
      "not_assessed"
    } else if (fault_ticks$s != 0) {
      "fault"
    } else {
      "pass"
    }
  }
  common <- list(
    status = summary$status,
    reason = if (is.null(summary$reason)) NULL else summary$reason,
    activeSeconds = .oba_source_seconds(active_ticks),
    coveredSeconds = .oba_source_seconds(covered_ticks),
    faultSeconds = .oba_source_seconds(fault_ticks)
  )
  list(summary = common, sourceSummary = source)
}
