.oba_ac_unoccupied_rows <- function(rows, config) {
  Filter(function(row) !.oba_ac_occupied(row$clock, config$schedule), rows)
}

.oba_ac_on_count <- function(rows) {
  count <- 0
  for (row in rows) if (row$proof == "on") count <- count + 1
  count
}

.oba_ac_run_percent <- function(rows) {
  if (!length(rows)) {
    return(.oba_ac_unmeasured("%", "unobserved", "unavailable"))
  }
  value <- .oba_ac_checked(.oba_ac_checked(100 * .oba_ac_on_count(rows)) / length(rows))
  .oba_ac_metric(value, "%")
}

.oba_ac_hours <- function(day, config) {
  buckets <- list()
  # Every observed local-hour bucket exists, including one with no eligible unoccupied sample.
  for (row in day$rows) {
    key <- .oba_ac_i_decimal(row$clock$hour)
    if (is.null(buckets[[key, exact = TRUE]])) {
      buckets[key] <- list(list(clock = row$clock, rows = list()))
    }
  }
  for (row in .oba_ac_unoccupied_rows(day$eligible, config)) {
    key <- .oba_ac_i_decimal(row$clock$hour)
    bucket <- buckets[[key]]
    bucket$rows[length(bucket$rows) + 1L] <- list(row)
    buckets[key] <- list(bucket)
  }
  lapply(buckets, function(bucket) {
    rows <- bucket$rows
    list(
      hourStartMicros = .oba_ac_i_decimal(bucket$clock$hour), localHourWithOffset =
        bucket$clock$hourLabel,
      unoccupiedSampleCount = length(rows), onCount = .oba_ac_on_count(rows),
      runPercent = .oba_ac_run_percent(rows)
    )
  }) |> unname()
}

.oba_ac_unoccupied <- function(day, record, config, parameters, reason) {
  rows <- .oba_ac_unoccupied_rows(day$eligible, config)
  record$metrics$unoccupiedRunPercent <- if (!is.null(reason)) {
    .oba_ac_unmeasured("%", reason)
  } else {
    .oba_ac_run_percent(rows)
  }
  record$metrics$unoccupiedSampleCount <- .oba_ac_metric(as.double(length(rows)), "count")
  record$metrics$unoccupiedOnCount <- .oba_ac_metric(.oba_ac_on_count(rows), "count")
  record$hourlyObservations <- .oba_ac_hours(day, config)
  companion <- list(
    id = "unoccupiedPressureInconsistency", state = "not_evaluated",
    reason = if (is.null(reason)) "short_circuit" else reason,
    metrics = list(meanUnoccupiedPressure = .oba_ac_unmeasured(
      "inH2O",
      if (is.null(reason)) "short_circuit" else reason
    ))
  )
  if (is.null(reason) && !length(rows)) {
    record$calendar$qualityIssues <- c(record$calendar$qualityIssues, list("no_unoccupied_data"))
    record$reason <- "no_unoccupied_data"
    record$components[[1L]] <- .oba_ac_component(
      "runFractionAbove", reason = "no_unoccupied_data"
    )
    companion$state <- "not_assessed"
    companion$reason <- "no_unoccupied_data"
    companion$metrics$meanUnoccupiedPressure <- .oba_ac_unmeasured(
      "inH2O", "unobserved", "unavailable"
    )
  } else if (is.null(reason)) {
    outcome <- record$metrics$unoccupiedRunPercent$value > parameters$unoccupiedRunThreshold
    record$status <- if (outcome) "fault" else "pass"
    record$components[[1L]] <- .oba_ac_component("runFractionAbove", outcome)
    if (!outcome) {
      pressure <- tryCatch(.oba_ac_mean(vapply(rows, function(row) row$means$ductPressure, 0)),
        oba_aircx_arithmetic = function(error) NULL
      )
      if (is.null(pressure)) {
        companion$state <- "not_assessed"
        companion$reason <- "arithmetic_unavailable"
        companion$metrics$meanUnoccupiedPressure <- .oba_ac_unmeasured(
          "inH2O",
          "arithmetic_unavailable", "unavailable"
        )
      } else {
        companion$state <- if (pressure >=
                                 parameters$unoccupiedPressureThreshold) {
          "fault"
        } else {
          "pass"
        }
        companion["reason"] <- list(NULL)
        companion$metrics$meanUnoccupiedPressure <- .oba_ac_metric(pressure, "inH2O")
      }
    }
  }
  record$companions <- list(companion)
  record
}
