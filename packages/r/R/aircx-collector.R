.oba_ac_collector <- function(id) {
  state <- new.env(parent = emptyenv())
  state$id <- id
  state$rows <- list()
  state$started <- NULL
  state
}

.oba_ac_append <- function(bank, row) {
  bank$rows[length(bank$rows) + 1L] <- list(row)
  invisible(NULL)
}

.oba_ac_interrupt <- function(bank, clock, reason) {
  record <- NULL
  if (length(bank$rows)) {
    record <- list(
      collectorId = bank$id, bounds = .oba_ac_bounds(bank$rows),
      interruptedAtMicros = clock$tickText, reason = reason
    )
  }
  bank$rows <- list()
  bank$started <- NULL
  record
}

.oba_ac_ready <- function(bank, duration) {
  rows <- bank$rows
  length(rows) > 0L && .oba_ac_duration(.oba_ac_span(
    rows[[1L]]$clock,
    rows[[length(rows)]]$clock
  ), duration) >= 0
}

.oba_ac_pending <- function(bank, duration = NULL, minimum = NULL) {
  if (!length(bank$rows) && is.null(bank$started)) {
    return(NULL)
  }
  reason <- if (!length(bank$rows)) "warmup" else "window_pending"
  if (!is.null(duration) && !is.null(minimum) && .oba_ac_ready(bank, duration) &&
        length(bank$rows) < minimum) {
    reason <- "insufficient_count"
  }
  list(
    collectorId = bank$id, kind = "window", bounds = .oba_ac_bounds(bank$rows),
    reason = reason, calendar = NULL, qualityIssues = list()
  )
}

.oba_ac_ordinary <- function(bank, row, config, parameters, spec) {
  completed <- NULL
  if (config$group == "airside") {
    if (is.null(bank$started)) bank$started <- row$clock
    elapsed <- .oba_ac_span(bank$started, row$clock)
    if (.oba_ac_duration(elapsed, 900) < 0) {
      return(list(record = NULL, warmup = TRUE))
    }
    if (.oba_ac_ready(bank, parameters$analysisWindowSeconds)) {
      completed <- if (length(bank$rows) < parameters$minimumSamples) {
        .oba_ac_record(spec, bank$rows, row$clock, reason = "insufficient_count")
      } else {
        .oba_ac_diagnosis(spec, bank$rows, row$clock, parameters, config)
      }
      bank$rows <- list()
    }
    .oba_ac_append(bank, row)
  } else {
    .oba_ac_append(bank, row)
    reason <- NULL
    if (config$group == "economizer" && .oba_ac_ready(bank, parameters$maximumSpanSeconds)) {
      reason <- "maximum_span_exceeded"
    } else if (.oba_ac_ready(bank, parameters$analysisWindowSeconds)) {
      if (length(bank$rows) >= parameters$minimumSamples) {
        reason <- "ready"
      } else if (config$group == "hot-water") {
        reason <- "insufficient_count"
      }
    }
    if (!is.null(reason)) {
      completed <- if (reason == "ready") {
        .oba_ac_diagnosis(
          spec, bank$rows, row$clock,
          parameters, config
        )
      } else {
        .oba_ac_record(spec, bank$rows, row$clock, reason = reason)
      }
      bank$rows <- list()
    }
  }
  list(record = completed, warmup = FALSE)
}

.oba_ac_accept <- function(row, parent, config, parameters, associated) {
  row$means <- parent$means
  row$target <- .oba_ac_target(row, config, associated)
  row$proof <- parent$proof
  if (config$group == "airside") {
    for (definition in list(
      c("zoneReheat", "reheatFraction", "reheatOnThreshold"),
      c("zoneDampers", "damperFraction", "highDamperThreshold")
    )) {
      if (!definition[3L] %in% names(parameters)) next
      members <- parent$members[[definition[1L]]]
      count <- 0
      for (value in members) if (value > parameters[[definition[3L]]]) count <- count + 1
      row$means[definition[2L]] <- list(.oba_ac_checked(count / length(members)))
    }
  }
  row
}
