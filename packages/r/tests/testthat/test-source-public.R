test_that("public Source calls preserve clocks and exact five fields", {
  testthat::skip_if_not(isTRUE(
    oba_describe("openfdd.fc1")$implementations$r$status %in% c("implemented", "verified")
  ))
  input <- data.frame(
    timestamp_utc = c("2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"),
    discharge_air_static_pressure = c(100, 100),
    discharge_air_static_pressure_setpoint = c(250, 250),
    supply_fan_speed_command = c(100, 100),
    supply_fan_command = c(1, 1), supply_fan_operating_status = c(1, 1),
    operating_status = c(1, 1)
  )
  original <- input
  plain <- oba_run("openfdd.fc1", input, list(confirmationSeconds = 0))
  captured <- oba_run_with_diagnostics("openfdd.fc1", input, list(confirmationSeconds = 0))
  expect_identical(input, original)
  expect_identical(plain$timestamp_utc, original$timestamp_utc)
  expect_identical(plain$raw, c(TRUE, TRUE))
  expect_identical(plain$confirmed, c(TRUE, TRUE))
  expect_identical(.oba_source_public_fields(plain), .oba_source_public_fields(captured))
  expect_identical(
    attr(captured, "sourceExecution")$clockMicroseconds,
    as.list(c("1767225600000000", "1767225660000000"))
  )
  expect_identical(
    attr(captured, "diagnostics")$wire.discharge_air_static_pressure, as.list(c(100, 100))
  )
  error <- tryCatch(oba_run("openfdd.fc1", NULL, streaming = TRUE), oba_source_error = identity)
  expect_identical(error$code, "unsupported_streaming")
})

test_that("Source empty JSON includes explicit nullable sourceSummary", {
  testthat::skip_if_not(isTRUE(
    oba_describe("openfdd.fc1")$implementations$r$status %in% c("implemented", "verified")
  ))
  frame <- data.frame(
    timestamp_utc = character(), discharge_air_static_pressure = numeric(),
    discharge_air_static_pressure_setpoint = numeric(), supply_fan_speed_command = numeric()
  )
  result <- oba_run("openfdd.fc1", frame)
  fields <- .oba_source_public_fields(result)
  expect_true("sourceSummary" %in% names(fields))
  expect_null(fields$sourceSummary)
  text <- jsonlite::toJSON(fields, auto_unbox = TRUE, null = "null", na = "null")
  expect_match(text, '"sourceSummary":null', fixed = TRUE)
})

test_that("public Source transport keeps large exact ISO microticks", {
  testthat::skip_if_not(isTRUE(
    oba_describe("openfdd.fc1")$implementations$r$status %in% c("implemented", "verified")
  ))
  clock <- c("9999-12-31T23:59:59.999998Z", "9999-12-31T23:59:59.999999Z")
  input <- data.frame(
    timestamp_utc = clock, discharge_air_static_pressure = 100,
    discharge_air_static_pressure_setpoint = 250, supply_fan_speed_command = 100,
    supply_fan_operating_status = 1, operating_status = 1
  )
  actual <- oba_run_with_diagnostics("openfdd.fc1", input, list(confirmationSeconds = 0))
  expect_identical(actual$timestamp_utc, clock)
  expect_identical(
    attr(actual, "sourceExecution")$clockMicroseconds,
    as.list(c("253402300799999998", "253402300799999999"))
  )
  expect_identical(attr(actual, "summary")$faultSeconds, 0.000001)
})

test_that("canonical companion preserves the existing output shape", {
  frame <- data.frame(
    timestamp_utc = as.POSIXct(c(0, 60), origin = "1970-01-01", tz = "UTC"),
    sensor_value = c(10, 10), supply_fan_operating_status = c(1, 1),
    supply_fan_command = c(1, 1)
  )
  expect_identical(
    oba_run_with_diagnostics("oba.sensor.flatline", frame),
    oba_run("oba.sensor.flatline", frame)
  )
})


test_that("CSV equipment identifiers survive the one-equipment guard", {
  testthat::skip_if_not(isTRUE(
    oba_describe("openfdd.fc1")$implementations$r$status %in% c("implemented", "verified")
  ))
  path <- tempfile(fileext = ".csv")
  on.exit(unlink(path), add = TRUE)
  header <- paste(
    "timestamp_utc,equipment_id,discharge_air_static_pressure,",
    "discharge_air_static_pressure_setpoint,supply_fan_speed_command",
    sep = ""
  )
  rows <- c(
    "2026-01-01T00:00:00Z,AHU-A,100,250,100",
    "2026-01-01T00:01:00Z,AHU-B,100,250,100"
  )
  writeLines(c(header, rows), path)
  data <- .oba_source_csv(path)
  expect_identical(data$equipment_id, c("AHU-A", "AHU-B"))
  error <- tryCatch(oba_run("openfdd.fc1", data), oba_source_error = identity)
  expect_identical(error$code, "invalid_input")
  writeLines(c(header, gsub("AHU-B", "AHU-A", rows, fixed = TRUE)), path)
  data <- .oba_source_csv(path)
  expect_identical(data$equipment_id, c("AHU-A", "AHU-A"))
  expect_s3_class(oba_run("openfdd.fc1", data), "data.frame")
})


test_that("absent Source capability refuses before invalid inputs", {
  original <- oba_describe
  for (capability in list(NULL, list(status = "not_implemented"))) {
    local <- capability
    testthat::local_mocked_bindings(oba_describe = function(id) {
      card <- original(id)
      card$implementations$r <- local
      card
    })
    expect_error(oba_run("openfdd.fc1", NULL, list(pressureError = TRUE)),
      class = "oba_not_implemented"
    )
    expect_error(oba_run_with_diagnostics("openfdd.fc1", NULL, streaming = TRUE),
      class = "oba_not_implemented"
    )
  }
})


test_that("verified Source capability admits the same native kernel", {
  original <- oba_describe
  testthat::local_mocked_bindings(oba_describe = function(id) {
    card <- original(id)
    card$implementations$r$status <- "verified"
    card
  })
  frame <- data.frame(
    timestamp_utc = character(), discharge_air_static_pressure = numeric(),
    discharge_air_static_pressure_setpoint = numeric(), supply_fan_speed_command = numeric()
  )
  actual <- .oba_source_public_fields(oba_run("openfdd.fc1", frame))
  expect_identical(actual$summary$status, "not_assessed")
  expect_identical(actual$summary$reason, "no_data")
  expect_null(actual$sourceSummary)
})
