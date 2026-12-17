# Independent literal controls were frozen before these native helpers existed.
test_that("schedule source occupancy labels retain literal-space and numeric semantics", {
  inputs <- c("unoccupied", "  OFF  ", "\toff\t", "-Infinity", "NaN", "-0x1p-1075")
  expected <- c(TRUE, TRUE, FALSE, TRUE, FALSE, FALSE)
  actual <- vapply(inputs, function(value) {
    .oba_sched_unoccupied(.oba_ac_string(utf8ToInt(value)))
  }, FALSE)
  expect_identical(unname(actual), expected)
  expect_false(.oba_sched_unoccupied(.oba_ac_string(c(111L, 102L, 102L, 0L))))
})

test_that("ranked motor proof does not OR a later on source over a known off source", {
  columns <- list(
    supply_fan_operating_status = 0, pump_operating_status = 1,
    supply_fan_command = 1
  )
  expect_identical(.oba_sched_proof(columns, names(columns), 1L), FALSE)
})

test_that("source current forward hold participates in confirmation", {
  expected <- c(FALSE, FALSE, TRUE, TRUE)
  actual <- .oba_sched_confirm(
    rep(TRUE, 4L), c(600, 600, 600, 0) * 1000000,
    rep(FALSE, 4L), list(confirm_seconds = .oba_source_num_parse("1800"))
  )
  expect_identical(actual, expected)
})

test_that("RESET affine arithmetic is distinct from TRIM missing-fan policy", {
  missing <- stats::setNames(as.list(rep(NA_real_, 10L)), c(
    "operating_status", "supply_fan_operating_status", "supply_fan_command",
    "discharge_air_temperature_setpoint", "outdoor_air_intake_temperature",
    "discharge_air_static_pressure", "discharge_air_static_pressure_reset_request_count",
    "discharge_air_temperature", "weather_service_air_temperature",
    "discharge_air_static_pressure_setpoint"
  ))
  row <- missing
  row$discharge_air_temperature_setpoint <- 13
  row$outdoor_air_intake_temperature <- 24
  controls <- list(reset_slope = 25, reset_oat_ref = 20, reset_sat_at_ref = 10, reset_err = 1)
  expect_true(.oba_reset_1(row, controls, 1))
  expect_false(.oba_reset_1(row, controls, NA_real_))
  row$discharge_air_static_pressure <- 400
  row$discharge_air_static_pressure_reset_request_count <- 0.75
  expect_true(.oba_trim_1(row, list(duct_hi = 335.934, request_lo = 1), NA_real_))
  expect_false(.oba_trim_1(row, list(duct_hi = 335.934, request_lo = 1), 0))
})

test_that("six unavailable profiles do not force payload or streaming promises", {
  for (id in c(.oba_sr_ids(), .oba_sr_ids(FALSE))) {
    if (oba_describe(id)$implementations$r$status != "not_implemented") next
    poison <- function() stop("caller promise was touched")
    actual <- if (id %in% .oba_sr_ids()) {
      oba_run_schedule_runtime_json(id, poison(), streaming = poison())
    } else {
      oba_run_reset_trim_json(id, poison(), streaming = poison())
    }
    error <- .oba_ac_get(.oba_ac_json_parse(actual), "error", TRUE)
    code <- .oba_ac_get(error, if (id %in% .oba_sr_ids()) "kind" else "code", TRUE)
    expect_true(.oba_ac_equal(code, "not_implemented"))
    expect_error(oba_run(id, poison(), poison(), streaming = poison()),
      class = "oba_not_implemented"
    )
    expect_error(oba_run_with_diagnostics(id, poison(), poison(), streaming = poison()),
      class = "oba_not_implemented"
    )
  }
})

test_that("canonical source selectors use fixed ASCII IDs without locale case conversion", {
  expect_identical(
    .oba_sr_sources(), c("SCHED-1", "SCHED-247", "SCHED-MOTOR-OFFHRS", "SHORT-CYCLE")
  )
  expect_identical(.oba_sr_sources(FALSE), c("RESET-1", "TRIM-1"))
  expect_identical(.oba_sr_sources(FALSE)[match("openfdd.trim-1", .oba_sr_ids(FALSE))], "TRIM-1")
})
