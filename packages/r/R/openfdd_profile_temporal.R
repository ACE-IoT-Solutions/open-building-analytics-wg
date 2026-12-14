.oba_source_own_fan <- function(row) {
  value <- row[["supply_fan_operating_status"]]
  if (is.na(value)) {
    value <- row[["supply_fan_command"]]
  }
  if (is.na(value)) {
    NA
  } else {
    value > 0.05
  }
}

.oba_source_ready <- function(fans, id, p) {
  consecutive <- 0
  result <- logical(length(fans))
  for (i in seq_along(fans)) {
    consecutive <- if (isTRUE(fans[i])) {
      consecutive + 1
    } else {
      0
    }
    ready <- if (id == "FC7") {
      consecutive >= p$startup_rows
    } else if (id == "FC6") {
      consecutive >= p$mode_rows
    } else {
      consecutive >= min(p$mode_rows, i)
    }
    if (id %in% c("FC3", "FC5", "FC8", "FC9")) {
      ready <- ready && consecutive >= p$startup_rows
    }
    result[i] <- ready
  }
  result
}

.oba_source_confirm <- function(raw, holds, gaps, p) {
  result <- logical(length(raw))
  total <- .oba_source_big("0")
  threshold <- .oba_source_big_pow10(p$confirmation$c, 6)
  for (i in seq_along(raw)) {
    if (i == 1 || raw[i] != raw[i - 1] || gaps[i - 1]) {
      total <- .oba_source_big("0")
    }
    total <- .oba_source_big_add(total, .oba_source_big_small(holds[i]))
    elapsed <- .oba_source_big_pow10(total, p$confirmation$scale)
    result[i] <- raw[i] && .oba_source_big_cmp(elapsed, threshold) >= 0
  }
  result
}

.oba_source_fc4 <- function(history, rows, fans, proven, p) {
  n <- length(rows)
  modes <- vapply(rows, function(row) row[["operating_mode_status"]], 0)
  bound <- any(!is.na(modes))
  known <- on <- logical(n)
  last_tick <- NULL
  last_value <- NA_real_
  for (i in seq_len(n)) {
    if (!is.na(modes[i])) {
      last_tick <- history$ticks[[i]]
      last_value <- modes[i]
    }
    known[i] <- !bound || (
      !is.null(last_tick) && .oba_source_big_cmp(
        .oba_source_big_sub(
          history$ticks[[i]],
          last_tick

        ),
        .oba_source_big("3600000000")
      ) <= 0
    )
    on[i] <- !bound || (!is.na(last_value) && last_value > 0.05)
  }
  hours <- vapply(history$ticks, .oba_source_hour, "")
  counts <- new.env(hash = TRUE, parent = emptyenv())
  previous <- NA_real_
  states <- rep(NA_real_, n)
  for (i in seq_len(n)) {
    if (!proven[i]) {
      next
    }
    row <- rows[[i]]
    cooling <- row[["cooling_valve_position_command"]]
    damper <- row[["outdoor_air_intake_damper_position_command"]]
    heating <- row[["heating_valve_position_command"]]
    state <- if (!isTRUE(fans[i])) {
      0
    } else if (!is.na(cooling) && cooling > 0.1) {
      3
    } else if (!is.na(damper) && damper > 0.5) {
      2
    } else if (!is.na(heating) && heating > 0) {
      4
    } else {
      1
    }
    states[i] <- state
    key <- hours[i]
    values <- if (exists(key, envir = counts, inherits = FALSE)) {
      get(key, counts)
    } else {
      numeric(4)
    }
    if (state != 0 && !is.na(previous) && state != previous) {
      values[state] <- values[state] + 1
    }
    assign(key, values, envir = counts)
    previous <- state
  }
  raw <- logical(n)
  row_counts <- matrix(0, nrow = n, ncol = 4)
  for (i in seq_len(n)) {
    values <- if (exists(hours[i], envir = counts, inherits = FALSE)) {
      get(hours[i], counts)
    } else {
      numeric(4)
    }
    row_counts[i, ] <- values
    raw[i] <- proven[i] && known[i] && on[i] && max(values) > p$wire[["delta_os_max"]]
  }
  list(raw = raw, known = known, on = on, states = states, counts = row_counts)
}
