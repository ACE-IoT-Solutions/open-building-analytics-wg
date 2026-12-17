econ_literal_packet <- function() {
  jsonlite::fromJSON(test_path("..", "fixtures", "economizer", "hand-controls.json"),
    simplifyVector = FALSE
  )
}

test_that("six handwritten predicates satisfy preimplementation hand lemmas", {
  predicates <- list(
    .oba_econ_predicate_1, .oba_econ_predicate_2, .oba_econ_predicate_3,
    .oba_econ_predicate_4, .oba_econ_predicate_5, .oba_econ_predicate_6
  )
  for (control in econ_literal_packet()$predicateControls) {
    expect_identical(predicates[[control$rule]](control$row, control$parameters), control$expected,
      info = control$id
    )
  }
})

test_that("passive weather reduces independently and respects inclusive source age", {
  control <- econ_literal_packet()$weatherControl
  ticks <- function(values) lapply(values, .oba_source_clock_float)
  numbers <- function(values) vapply(values, function(x) if (is.null(x)) NA_real_ else x, 0)
  roles <- c("weather_service_air_temperature", "weather_service_air_dew_point_temperature")
  frame <- list(
    ticks = ticks(control$weatherSeconds),
    columns = stats::setNames(list(numbers(control$db), numbers(control$dp)), roles)
  )
  history <- list(
    ticks = ticks(control$historySeconds),
    columns = stats::setNames(rep(list(rep(NA_real_, 4L)), 2L), roles)
  )
  actual <- .oba_econ_fill_weather(history, .oba_econ_weather(frame))
  expect_identical(actual$columns[[roles[1]]], numbers(control$expectedDB))
  expect_identical(actual$columns[[roles[2]]], numbers(control$expectedDP))
})

test_that("all real economizer NIM cards refuse before caller promises", {
  for (id in .oba_econ_ids()) {
    card <- oba_describe(id)
    if (card$implementations$r$status != "not_implemented") next
    poison <- function() stop("caller payload was touched")
    for (invoke in list(
      function() oba_run_economizer(id, poison(), poison(), poison(), poison(), poison()),
      function() oba_run_economizer_json(id, poison(), poison()),
      function() oba_run_economizer_csv_json(id, poison(), poison(), poison(), poison())
    )) {
      actual <- tryCatch(invoke(), oba_economizer_error = identity)
      if (inherits(actual, "oba_economizer_error")) {
        expect_identical(unclass(actual)$code, "not_implemented")
      } else {
        expect_identical(jsonlite::fromJSON(actual)$error$code, "not_implemented")
      }
    }
  }
})
