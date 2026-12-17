.oba_sched_num_cmp <- function(left, right) {
  scale <- max(left$scale, right$scale)
  .oba_source_big_cmp(
    .oba_source_big_pow10(left$c, scale - left$scale),
    .oba_source_big_pow10(right$c, scale - right$scale)
  )
}

.oba_sched_float <- function(value) .oba_source_num_float(value)

.oba_sched_elapsed <- function(ticks) .oba_source_num(ticks, 6)

.oba_sched_physical <- function(ticks) {
  intervals <- .oba_source_intervals(ticks)
  intervals$delta <- lapply(seq_along(ticks), function(i) {
    if (i == length(ticks)) {
      .oba_source_big("0")
    } else {
      .oba_source_big_sub(ticks[[i + 1L]], ticks[[i]])
    }
  })
  intervals
}

.oba_sched_proof <- function(columns, roles, count) {
  result <- rep(NA, count)
  for (i in seq_len(count)) {
    for (role in roles) {
      value <- columns[[role]][i]
      if (!is.na(value)) {
        threshold <- if (endsWith(role, "_command") && role != "supply_fan_command") 0.5 else 0.05
        result[i] <- value > threshold
        break
      }
    }
  }
  result
}

.oba_sched_total <- function(holds, mask = rep(TRUE, length(holds))) {
  zero <- .oba_source_num_parse("0.0")
  total <- zero
  for (i in seq_along(holds)) {
    value <- if (mask[i] && holds[i] != 0) {
      .oba_sched_elapsed(.oba_source_big_small(holds[i]))
    } else {
      zero
    }
    total <- .oba_source_num_add(total, value)
  }
  total
}

.oba_sched_totals <- function(holds, confirmed) {
  covered <- .oba_sched_total(holds)
  fault <- .oba_sched_total(holds, confirmed)
  hour <- .oba_source_num_parse("3600.0")
  percent <- if (covered$c$s == 0) {
    NULL
  } else {
    .oba_sched_float(.oba_source_num_div(
      .oba_source_num_mul(.oba_source_num_parse("100.0"), fault), covered
    ))
  }
  list(
    fault_hours = .oba_sched_float(.oba_source_num_div(fault, hour)),
    covered_hours = .oba_sched_float(.oba_source_num_div(covered, hour)), fault_pct = percent
  )
}

.oba_sched_confirm <- function(raw, holds, gaps, parameters) {
  .oba_source_confirm(raw, holds, gaps, list(confirmation = parameters$confirm_seconds))
}

.oba_sched_response <- function(input, summary, raw, confirmed, holds, counted) {
  list(
    profile = .oba_sr_profile(), ruleId = input$source, equipmentId = input$equipment,
    summary = summary, trace = list(
      timestampUtc = input$timestamps, raw = as.list(raw),
      confirmed = as.list(confirmed), heldSeconds = as.list(holds / 1000000),
      countedSeconds = as.list(counted / 1000000)
    )
  )
}

.oba_sched_status_roles <- function() {
  c(
    "supply_fan_operating_status", "pump_operating_status", "chilled_water_pump_operating_status",
    "chiller_operating_status", "compressor_operating_status"
  )
}
