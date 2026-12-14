test_that("arbitrary primitive role names never replace the observation clock", {
  fixture <- test_path("fixtures", "stage-alias-timestamp")
  hand <- jsonlite::fromJSON(file.path(fixture, "input.json"), simplifyVector = FALSE)
  expected <- jsonlite::fromJSON(file.path(fixture, "expected.json"), simplifyVector = FALSE)
  expected$summary <- lapply(expected$summary, function(x) if (is.numeric(x)) as.double(x) else x)
  series <- function(values) vapply(values, function(x) if (is.null(x)) NA else x, NA)
  for (role in c("timestamp_utc", "epoch", "original", "ts", ".oba_input_1")) {
    config <- hand$config
    config$current_required <- unlist(config$current_required)
    config$fan$role <- role
    inputs <- hand$inputs
    names(inputs$columns) <- c(role, "temperature")
    before <- inputs
    result <- oba_evaluate_stages(inputs, config, function(current, processed) {
      expect_identical(names(current), c(role, "temperature"))
      expect_identical(names(processed), c(role, "temperature"))
      current[["temperature"]] > 0
    })
    expect_identical(result$raw, series(expected$raw))
    expect_identical(result$confirmed, series(expected$confirmed))
    expect_identical(attr(result, "summary")[names(expected$summary)], expected$summary)
    expect_identical(as.numeric(result$timestamp_utc), as.double(unlist(inputs$timestamps)))
    expect_identical(attr(result, "timeline")$timestamps, as.double(unlist(inputs$timestamps)))
    expect_identical(inputs, before)
    # The same physical column may explicitly bind both proof and state.
    config$gate <- list(role = role, allowed = 1)
    gated <- oba_evaluate_stages(inputs, config, function(current, processed) {
      current[["temperature"]] > 0
    })
    expect_identical(gated$raw, series(expected$raw))
    expect_identical(attr(gated, "summary")[names(expected$summary)], expected$summary)
  }
})

test_that("one aliased proof/state/window role retains its public callback name", {
  for (role in c("timestamp_utc", "epoch", "original", "ts", ".oba_input_1")) {
    config <- list(
      fan = list(role = role, source = "status", threshold = .05),
      windows = list(list(role = role, seconds = 0, diagnostic = "mean")),
      gate = list(role = role, allowed = 1), max_gap_seconds = 3600,
      confirmation_seconds = 0, coverage_floor = 0
    )
    inputs <- list(timestamps = c(0, 60, 120), columns = stats::setNames(list(c(1, 2, 1)), role))
    result <- oba_evaluate_stages(inputs, config, function(current, processed) {
      expect_identical(names(current), role)
      expect_identical(names(processed), role)
      current[[role]] > 0 && processed[[role]] > 0
    })
    # State 2 is proven running but unsupported: only the first 60 seconds are active.
    expect_identical(result$raw, c(TRUE, NA, TRUE))
    expect_identical(result$confirmed, c(TRUE, NA, TRUE))
    expect_identical(attr(result, "diagnostics")$mean, c(1, 2, 1))
    expect_identical(as.numeric(result$timestamp_utc), c(0, 60, 120))
    expect_identical(attr(result, "summary")$activeSeconds, 60)
    expect_identical(attr(result, "summary")$coveredSeconds, 60)
    expect_identical(attr(result, "summary")$faultSeconds, 60)
  }
})
