fixture <- function(times = c(0, 60, 120, 180)) {
  data.frame(
    timestamp_utc = as.POSIXct(times, origin = "1970-01-01", tz = "UTC"),
    discharge_air_static_pressure = rep(100, length(times)),
    discharge_air_static_pressure_setpoint = rep(250, length(times)),
    supply_fan_speed_command = rep(100, length(times)),
    supply_fan_operating_status = rep(1, length(times)),
    zone_group_mode_last_changed_at = rep(0, length(times))
  )
}
fast <- list(smoothingSeconds = 0, modeDelaySeconds = 0, confirmationSeconds = 120)
test_that("held-time mean excludes the current value", {
  mean <- openbuildinganalytics:::.oba_mean(c(0, 60, 120), c(100, 200, 300), 120, 120)
  expect_equal(mean, 150)
})
test_that("confirmation counts only intervals after its deadline", {
  result <- oba_run("g36.mzvav.fc01", fixture(), fast)
  expect_identical(result$confirmed, c(FALSE, FALSE, TRUE, TRUE))
  expect_equal(attr(result, "summary")$faultSeconds, 60)
})
test_that("missing evidence resets streak without restarting activation", {
  data <- fixture(c(0, 60, 120, 180, 240))
  data$discharge_air_static_pressure[2] <- NA_real_
  result <- oba_run("g36.mzvav.fc01", data, c(fast, list(holdoffSeconds = 120)))
  expect_identical(result$raw, c(NA, NA, TRUE, TRUE, TRUE))
  expect_identical(result$confirmed, c(NA, NA, FALSE, FALSE, TRUE))
})
test_that("sparse control events split summary but retain original-row outputs", {
  data <- fixture(c(0, 120))
  result <- oba_run("g36.mzvav.fc01", data, list(
    smoothingSeconds = 0,
    modeDelaySeconds = 0, confirmationSeconds = 120, testModeStartedAt = 30,
    testModeDurationSeconds = 60
  ))
  expect_length(result$raw, 2)
  expect_equal(attr(result, "timeline")$timestamps, c(0, 30, 90, 120))
  expect_equal(attr(result, "summary")$faultSeconds, 60)
})
test_that("oversized gaps reset history and contribute no held time", {
  result <- oba_run("g36.mzvav.fc01", fixture(c(0, 60, 4000, 4060)), fast)
  expect_equal(attr(result, "summary")$activeSeconds, 120)
  expect_equal(attr(result, "summary")$faultSeconds, 0)
})
test_that("UTC shape, required columns and numeric parameters are enforced", {
  data <- fixture()
  expect_error(oba_run("g36.mzvav.fc01", data, list(holdoffSeconds = TRUE)), "invalid parameter")
  expect_error(oba_run("g36.mzvav.fc01", data, list(made_up = 1)), "unknown parameter")
  attr(data$timestamp_utc, "tzone") <- "America/New_York"
  expect_error(oba_run("g36.mzvav.fc01", data), "UTC")
  data <- fixture()
  data$timestamp_utc[2] <- data$timestamp_utc[1]
  expect_error(oba_run("g36.mzvav.fc01", data), "increasing")
  data <- fixture()
  data$discharge_air_static_pressure <- NULL
  expect_error(oba_run("g36.mzvav.fc01", data), "required")
})
test_that("caller-owned data.tables are not modified", {
  data <- data.table::as.data.table(fixture())
  data$zone_group_mode_last_changed_at[1] <- 10
  before <- data.table::copy(data)
  invisible(oba_run("g36.mzvav.fc01", data, fast))
  expect_identical(data, before)
})

test_that("transition windows retain their left anchor and range excludes current", {
  values <- openbuildinganalytics:::.oba_values(c(0, 60, 120, 180), c(1, 2, 2, 3), 180, 120)
  expect_equal(values, c(2, 2, 3))
  expect_equal(sum(diff(values) != 0), 1)
  history <- openbuildinganalytics:::.oba_values(c(0, 60, 120), c(2, 4, 100), 120, 120)
  expect_equal(diff(range(head(history, -1))), 2)
})
