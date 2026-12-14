test_that("classifier ingress stays strict and validates all columns", {
  binding <- list(
    contractVersion = "g36-mzvav-state-1", mode = "supplied",
    fanProof = list(source = "status", column = "fan", threshold = 0.05),
    stateColumn = "state"
  )
  inputs <- list(timestamps = c(0, 60), columns = list(fan = c(1, 1), state = list("1", TRUE)))
  rows <- oba_classify_operating_state(binding, inputs)$rows
  expect_identical(vapply(rows, `[[`, "", "reason"), rep("missing_input", 2))
  inputs$timestamps <- list("0", 60)
  expect_identical(
    oba_classify_operating_state(binding, inputs)$error,
    list(code = "invalid_timestamp", path = "/rows/0")
  )
  inputs$columns$extra <- 1
  expect_identical(
    oba_classify_operating_state(binding, inputs)$error,
    list(code = "invalid_input_shape", path = "/columns/extra")
  )
  binding$fanProof$column <- "a~b"
  binding$stateColumn <- "a/b"
  expect_identical(
    oba_classify_operating_state(binding, list(timestamps = 0, columns = list()))$error,
    list(code = "missing_column", path = "/columns/a~0b")
  )
})

test_that("classifier status may exceed percent range but aliased commands may not", {
  binding <- list(
    contractVersion = "g36-mzvav-state-1", mode = "derived",
    fanProof = list(source = "status", column = "fan", threshold = 0.05),
    topology = "relief_separate_minimum", heatingCoil = list(installed = FALSE),
    coolingCoil = list(installed = FALSE), damperColumn = "damper"
  )
  inputs <- list(timestamps = 0, columns = list(fan = 101, damper = 50))
  expect_identical(oba_classify_operating_state(binding, inputs)$rows[[1]]$state, 2L)
  binding$heatingCoil <- list(installed = TRUE, commandColumn = "fan")
  expect_identical(oba_classify_operating_state(binding, inputs)$rows[[1]]$reason, "invalid_input")
})

test_that("stage missing current blocks raw despite a known past mean", {
  config <- list(
    fan = list(role = "fan", source = "status", threshold = 0.05),
    windows = list(list(role = "x", seconds = 60, diagnostic = "meanX")),
    max_gap_seconds = 3600, confirmation_seconds = 0, coverage_floor = 0
  )
  inputs <- list(timestamps = c(0, 60, 120), columns = list(fan = c(1, 1, 1), x = c(10, NA, 10)))
  result <- oba_evaluate_stages(inputs, config, function(current, processed) processed[["x"]] > 0)
  expect_identical(result$raw, c(NA, NA, NA))
  expect_identical(attr(result, "diagnostics")$meanX, c(NA_real_, 10, NA_real_))
  expect_identical(attr(result, "summary")$coveredSeconds, 0)
  config$windows[[2]] <- config$windows[[1]]
  expect_error(oba_evaluate_stages(inputs, config, function(current, processed) TRUE), "duplicate")
})

test_that("thermal eligibility is independent of representable fraction arithmetic", {
  id <- "g36.mzvav.fc06"
  card <- oba_describe(id)
  params <- openbuildinganalytics:::.oba_params(card, list())
  roles <- vapply(card$roles$required, `[[`, "", "name")
  kernel <- openbuildinganalytics:::.oba_compile_kernel(id, roles, params)
  current <- stats::setNames(c(1e308, 20, 10, .2, 1, 1, 1, 0), roles)
  processed <- current
  result <- kernel(current, processed)
  expect_true(is.na(result$raw))
  expect_true(is.na(result$diagnostics$estimatedOutdoorAirFraction))
  expect_equal(result$diagnostics$inputEligibility, 1)
})

test_that("mixed-air arithmetic preserves source side grouping at large finite values", {
  roles <- c("mixed_air_temperature", "return_air_temperature", "outdoor_air_temperature_reference")
  p <- list(mixedAirError = 1, returnAirError = 0, outdoorAirError = 0)
  low <- openbuildinganalytics:::.oba_compile_kernel("g36.mzvav.fc02", roles, p)
  high <- openbuildinganalytics:::.oba_compile_kernel("g36.mzvav.fc03", roles, p)
  values <- stats::setNames(c(1e16, 1e16 + 2, 1e16 + 2), roles)
  expect_true(low(values, values)$raw)
  values <- stats::setNames(c(1e16 + 2, 1e16, 1e16), roles)
  expect_false(high(values, values)$raw)
})

test_that("CSV transport converts cells independently without permissive hex coercion", {
  path <- tempfile(fileext = ".csv")
  writeLines(c(
    "timestamp_utc,x", "2026-01-01T00:00:00Z,2", "2026-01-01T00:01:00Z,text",
    "2026-01-01T00:02:00Z,0x1", "2026-01-01T00:03:00Z,3e1"
  ), path)
  parsed <- openbuildinganalytics:::.oba_csv_frame(path)
  expect_identical(parsed$x, c(2, NA_real_, NA_real_, 30))
  expect_identical(attr(parsed$timestamp_utc, "tzone"), "UTC")
  unlink(path)
})

test_that("CSV UTC grammar rejects trailing garbage and duplicate timezones", {
  path <- tempfile(fileext = ".csv")
  malformed <- c(
    "2026-01-01T00:00:00-0500junkZ", "2026-01-01T00:00:00+0000garbageZ",
    "2026-01-01T00:00:00Z+00:00", "2026-01-01T00:00:00+00:00Z"
  )
  for (timestamp in malformed) {
    writeLines(c("timestamp_utc,x", paste0(timestamp, ",1")), path)
    expect_error(openbuildinganalytics:::.oba_csv_frame(path), "complete UTC ISO")
  }
  writeLines(c(
    "timestamp_utc,x", "2026-01-01T00:00:00.125Z,1",
    "2026-01-01T00:00:01.250+00:00,2"
  ), path)
  parsed <- openbuildinganalytics:::.oba_csv_frame(path)
  expect_identical(as.numeric(parsed$timestamp_utc) - 1767225600, c(.125, 1.25))
  unlink(path)
})
