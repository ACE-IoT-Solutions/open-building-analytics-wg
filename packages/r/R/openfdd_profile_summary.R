.oba_source_sum_numeric <- function(values) {
  result <- NULL
  for (value in values) {
    result <- if (is.null(result)) {
      value
    } else {
      .oba_source_num_add(result, value)
    }
  }
  result
}

.oba_source_sum_ticks <- function(holds, mask = rep(TRUE, length(holds))) {
  result <- .oba_source_big("0")
  for (i in seq_along(holds)) {
    if (mask[i]) {
      result <- .oba_source_big_add(result, .oba_source_big_small(holds[i]))
    }
  }
  result
}

.oba_source_seconds <- function(ticks) {
  as.double(.oba_source_num_text(.oba_source_num(ticks, 6)))
}

.oba_source_summary <- function(holds, active, confirmed, running, no_proof) {
  if (!length(holds)) {
    return(
      list(
        summary = list(
          status = "not_assessed",
          reason = "no_data",
          faultSeconds = 0,
          coveredSeconds = 0,
          activeSeconds = 0

        ),
        sourceSummary = NULL
      )
    )
  }
  zero <- .oba_source_num_parse("0.0")
  values <- lapply(
    holds,
    function(value) {
      if (value > 0) {
        .oba_source_num(.oba_source_big_small(value), 6)
      } else {
        zero
      }
    }
  )
  held <- .oba_source_sum_numeric(values)
  activity <- .oba_source_sum_numeric(
    lapply(
      seq_along(values),
      function(i) {
        if (active[i]) {
          values[[i]]
        } else {
          zero
        }
      }
    )
  )
  fault <- .oba_source_sum_numeric(
    lapply(
      seq_along(values),
      function(i) {
        if (confirmed[i]) {
          values[[i]]
        } else {
          zero
        }
      }
    )
  )
  held_ticks <- .oba_source_sum_ticks(holds)
  active_ticks <- .oba_source_sum_ticks(holds, active)
  fault_ticks <- .oba_source_sum_ticks(holds, confirmed)
  below <- (sum(running) / length(running)) * 100 < 5
  hour <- .oba_source_num_parse("3600.0")
  reason <- NULL
  if (no_proof) {
    source <- list(
      faultHours = NULL,
      coveredHours = "0.0",
      activeHours = "0.0",
      faultPercent = NULL
    )
    status <- "not_assessed"
    reason <- "source_no_run_proof"
    held_ticks <- active_ticks <- fault_ticks <- .oba_source_big("0")
  } else {
    percentage <- if (activity$c$s != 0) {
      .oba_source_num_div(
        .oba_source_num_mul(.oba_source_num_parse("100.0"), fault),
        activity

      )
    } else {
      zero
    }
    source <- list(
      faultHours = .oba_source_num_text(
        if (below) {
          zero
        } else {
          .oba_source_num_div(
            fault,
            hour

          )
        }
      ),
      coveredHours = .oba_source_num_text(.oba_source_num_div(held, hour)),
      activeHours = .oba_source_num_text(
        .oba_source_num_div(
          activity,
          hour
        )
      ),
      faultPercent = .oba_source_num_text(if (below) zero else percentage)

    )
    if (below) {
      status <- "not_assessed"
      reason <- "source_insufficient_running_samples"
      fault_ticks <- .oba_source_big("0")
    } else if (active_ticks$s == 0) {
      status <- "not_assessed"
      reason <- "no_active_time"
    } else {
      status <- if (fault_ticks$s > 0) {
        "fault"
      } else {
        "pass"
      }
    }
  }
  list(
    summary = list(
      status = status,
      reason = reason,
      faultSeconds = .oba_source_seconds(fault_ticks),
      coveredSeconds = .oba_source_seconds(
        held_ticks
      ),
      activeSeconds = .oba_source_seconds(active_ticks)

    ),
    sourceSummary = source

  )
}
