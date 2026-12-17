# First nonnull source role wins. Coverage requires all three assessment operands.
.oba_sched_motor <- function(input) {
  columns <- input$columns
  count <- length(input$ticks)
  roles <- c(
    .oba_sched_status_roles(), "supply_fan_command", "chilled_water_pump_command",
    "condenser_water_pump_command", "cooling_tower_fan_command"
  )
  proof <- .oba_sched_proof(columns, roles, count)
  time <- .oba_sched_physical(input$ticks)
  counted <- numeric(count)
  limit <- .oba_sched_float(.oba_source_num_add(
    .oba_source_num_mul(.oba_source_num_parse("100.0"), input$parameters$zone_sat_fraction),
    .oba_source_num_parse("-1e-9")
  ))
  raw <- logical(count)
  for (i in seq_len(count)) {
    occupancy <- columns$occupancy_status[[i]]
    satisfied <- columns$zone_satisfied_fraction[i]
    assessed <- !is.na(proof[i]) && !is.null(occupancy) && !is.na(satisfied)
    if (assessed) counted[i] <- time$holds[i]
    raw[i] <- assessed && proof[i] && .oba_sched_unoccupied(occupancy) && satisfied >= limit
  }
  confirmed <- .oba_sched_confirm(raw, time$holds, time$gaps, input$parameters)
  .oba_sched_response(
    input, .oba_sched_totals(counted, confirmed), raw, confirmed,
    time$holds, counted
  )
}
