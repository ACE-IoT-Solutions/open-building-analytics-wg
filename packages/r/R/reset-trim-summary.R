.oba_rt_summary <- function(equipment, holds, active, confirmed, skip) {
  covered <- .oba_sched_total(holds)
  activity <- .oba_sched_total(holds, active)
  fault <- .oba_sched_total(holds, confirmed)
  hour <- .oba_source_num_parse("3600.0")
  text <- function(value) .oba_source_num_text(.oba_source_num_div(value, hour))
  percentage <- if (skip) {
    NULL
  } else if (activity$c$s == 0) {
    "0.0"
  } else {
    .oba_source_num_text(.oba_source_num_div(.oba_source_num_mul(
      fault,
      .oba_source_num_parse("100.0")
    ), activity))
  }
  list(
    equipment_id = equipment, fault_hours = if (skip) NULL else text(fault),
    covered_hours = if (skip) "0.0" else text(covered),
    active_hours = if (skip) "0.0" else text(activity), fault_pct = percentage
  )
}
