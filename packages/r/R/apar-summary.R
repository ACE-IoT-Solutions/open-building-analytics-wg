.oba_apar_summary <- function(times, occupied, modes, allowed, raw, confirmed, reasons) {
  n <- length(times)
  duration <- numeric(n)
  if (n > 1L) duration[seq_len(n - 1L)] <- ifelse(diff(times) == 60, 60, 0)
  active <- !is.na(occupied) & occupied == 1 & (is.na(modes) | modes %in% allowed)
  covered <- active & !is.na(raw) & !is.na(confirmed)
  fault <- covered & !is.na(confirmed) & confirmed
  result <- list(
    status = "not_assessed", reason = NULL, faultSeconds = sum(duration[fault]),
    coveredSeconds = sum(duration[covered]), activeSeconds = sum(duration[active])
  )
  if (!n) {
    result$reason <- "no_data"
  } else if (sum(duration) == 0) {
    result$reason <- "no_active_time"
  } else if (result$faultSeconds > 0) {
    result$status <- "fault"
  } else if (result$coveredSeconds > 0) {
    result$status <- "pass"
  } else if (result$activeSeconds > 0) {
    priority <- c(
      "unrepresentable_arithmetic", "unknown_context", "missing_required_input",
      "input_ineligible", "occupancy_delay", "mode_delay", "transition_window_warmup"
    )
    present <- reasons[duration > 0 & active]
    relevant <- priority[priority %in% present]
    result$reason <- if (length(relevant)) relevant[1] else "no_coverage"
  } else if (any(duration > 0 & is.na(occupied))) {
    result$reason <- "unknown_occupancy"
  } else if (any(duration > 0 & !is.na(occupied) & occupied == 1 &
                   !is.na(modes) & !modes %in% allowed)) {
    result$reason <- "unsupported_operating_mode"
  } else {
    result$reason <- "unoccupied"
  }
  result
}
