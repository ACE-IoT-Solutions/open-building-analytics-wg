test_that("complete schema shape includes all diagnostics and no canonical timeline", {
  result <- .oba_vp_unavailable()
  expect_setequal(names(result), c("policyId", "raw", "confirmed", "diagnostics", "summary"))
  expect_setequal(names(result$diagnostics), c(
    "diagnosticsVersion", "error", "normalizedScore", "upperCusum", "lowerCusum",
    "rowReason", "resetReasons", "occupiedState", "occupiedElapsedMicroseconds",
    "upperCrossing", "lowerCrossing", "upperPeak", "lowerPeak", "upperCrossingCount",
    "lowerCrossingCount", "unknownOccupancySeconds", "validSampleCount"
  ))
  expect_false("timeline" %in% names(result))
})

test_that("typed metadata excludes R logical, classed and text quantities", {
  for (value in list(TRUE, "0", structure(0, class = "units"), complex(real = 0), NA_real_)) {
    expect_true(is.na(.oba_vp_number(value)))
  }
  expect_identical(.oba_vp_number(0L), 0)
  expect_true(is.na(.oba_vp_occupancy(1, "boolean", FALSE)))
  expect_true(is.na(.oba_vp_occupancy(TRUE, "numeric-zero-one", FALSE)))
  expect_identical(.oba_vp_occupancy(FALSE, "boolean", FALSE), FALSE)
  expect_identical(.oba_vp_occupancy(0, "numeric-zero-one", FALSE), FALSE)
})

test_that("native clock never silently projects R date classes", {
  date <- structure(0, class = c("POSIXct", "POSIXt"), tzone = "UTC")
  expect_error(.oba_vp_clock_coordinate(date, "/frame/timestamps/0"), class = "oba_vpacc_error")
})

test_that("diagnostic-only resets do not manufacture held endpoint time", {
  # Literal summary controls derive only from the adopted 60-second hold policy.
  diagnostics <- .oba_vp_diagnostics(1L)
  diagnostics$occupiedState[[1L]] <- "ready"
  summary <- .oba_vp_summary(list(TRUE), diagnostics, FALSE, 0)$summary
  expect_identical(summary, list(
    status = "not_assessed", reason = "no_active_time",
    faultSeconds = 0, coveredSeconds = 0, activeSeconds = 0
  ))
})
