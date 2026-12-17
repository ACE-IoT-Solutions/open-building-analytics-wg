# Original unoccupied own-fan screen; NULL zone temperature does not inhibit.
.oba_sched_1 <- function(input) {
  columns <- input$columns
  count <- length(input$ticks)
  low <- .oba_sched_float(input$parameters$comfort_low)
  high <- .oba_sched_float(input$parameters$comfort_high)
  raw <- vapply(seq_len(count), function(i) {
    occupancy <- columns$occupancy_status[[i]]
    fan <- columns$supply_fan_operating_status[i]
    temperature <- columns$zone_air_temperature[i]
    !is.null(occupancy) && !is.na(fan) && fan > 0.05 && .oba_sched_unoccupied(occupancy) &&
      (is.na(temperature) || (low <= temperature && temperature <= high))
  }, FALSE)
  time <- .oba_sched_physical(input$ticks)
  confirmed <- .oba_sched_confirm(raw, time$holds, time$gaps, input$parameters)
  .oba_sched_response(
    input, .oba_sched_totals(time$holds, confirmed), raw, confirmed,
    time$holds, time$holds
  )
}
