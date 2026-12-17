# Whole-window proof floor precedes always-on qualification; no missing-as-off policy.
.oba_sched_247 <- function(input) {
  count <- length(input$ticks)
  proof <- .oba_sched_proof(input$columns, c(
    .oba_sched_status_roles(),
    "chiller_electric_current", "cooling_tower_fan_command", "supply_fan_command",
    "chilled_water_pump_command"
  ), count)
  time <- .oba_sched_physical(input$ticks)
  counted <- ifelse(is.na(proof), 0, time$holds)
  on <- .oba_sched_total(counted, !is.na(proof) & proof)
  off <- .oba_sched_total(counted, !is.na(proof) & !proof)
  known <- .oba_source_num_add(on, off)
  window <- .oba_sched_elapsed(.oba_source_big_sub(input$ticks[[count]], input$ticks[[1L]]))
  floor <- if (.oba_sched_num_cmp(window, .oba_source_num_parse("86400")) >= 0) {
    window
  } else {
    .oba_source_num_parse("86400")
  }
  floor <- .oba_source_num_mul(.oba_source_num_parse("0.9"), floor)
  assessment <- if (known$c$s <= 0) {
    "no_proof"
  } else {
    if (.oba_sched_num_cmp(known, floor) < 0) "insufficient_proof" else "assessed"
  }
  qualifies <- assessment == "assessed" && .oba_sched_num_cmp(
    .oba_source_num_div(
      .oba_source_num_mul(.oba_source_num_parse("100.0"), on), known
    ),
    input$parameters$always_on_pct
  ) >= 0
  raw <- !is.na(proof) & proof & qualifies
  confirmed <- .oba_sched_confirm(raw, counted, time$gaps, input$parameters)
  summary <- .oba_sched_totals(counted, confirmed)
  if (assessment != "assessed") {
    summary["fault_hours"] <- list(NULL)
    summary["fault_pct"] <- list(NULL)
  }
  hour <- .oba_source_num_parse("3600.0")
  unknown <- .oba_source_num_add(window, .oba_source_num(
    .oba_source_big_neg(known$c), known$scale
  ))
  if (unknown$c$s < 0) unknown <- .oba_source_num_parse("0.0")
  summary$window_hours <- .oba_sched_float(.oba_source_num_div(window, hour))
  summary$proven_on_hours <- .oba_sched_float(.oba_source_num_div(on, hour))
  summary$proven_off_hours <- .oba_sched_float(.oba_source_num_div(off, hour))
  summary$unknown_hours <- .oba_sched_float(.oba_source_num_div(unknown, hour))
  summary$assessment <- assessment
  .oba_sched_response(input, summary, raw, confirmed, time$holds, counted)
}
