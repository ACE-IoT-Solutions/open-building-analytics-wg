test_that("AIRCx clock and date grammars consume the complete scalar subject", {
  packet <- jsonlite::fromJSON(
    test_path("fixtures/aircx/_generated/full-subject-clock.json"),
    simplifyVector = FALSE
  )
  cases <- Filter(function(control) control$kind != "fixture-utc", packet$cases)
  expect_length(cases, 44L)
  for (control in cases) {
    for (route in packet$routes[[control$kind]]) {
      lexical <- route != "typed"
      text <- control$text
      value <- if (lexical) {
        .oba_ac_json_parse(jsonlite::toJSON(text, auto_unbox = TRUE))
      } else {
        text
      }
      actual <- tryCatch({
        answer <- switch(control$kind,
          tick = .oba_ac_i_decimal(.oba_ac_tick_text(value, lexical, "/clock")),
          utc = .oba_ac_i_decimal(.oba_ac_utc_tick(value, lexical, "/clock")),
          date = .oba_ac_date_parse(if (lexical) .oba_ac_character(value, TRUE, TRUE) else value)
        )
        list(value = answer)
      }, oba_aircx_error = .oba_ac_envelope)
      expected <- control$expected
      if (control$kind == "date" && !is.null(expected$value)) {
        expect_identical(names(actual$value), names(expected$value))
        expect_true(all(vapply(actual$value, is.numeric, FALSE)))
        expect_identical(lapply(actual$value, as.double), lapply(expected$value, as.double))
      } else {
        expect_identical(actual, expected)
      }
    }
  }
  # A JSON document's permitted trailing whitespace is not part of a clock string.
  expect_identical(.oba_ac_number(.oba_ac_json_parse("1\n"), TRUE), 1)
})
