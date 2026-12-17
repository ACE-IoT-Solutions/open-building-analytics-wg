test_that("AIRCx status-any admits enum evidence and retains on-wins-unknown", {
  packet <- jsonlite::fromJSON(
    test_path("fixtures/aircx/_generated/proof-enum.json"),
    simplifyVector = FALSE
  )
  expect_length(packet$cases, 23L)
  for (control in packet$cases) {
    for (route in packet$routes) {
      lexical <- route == "owned"
      columns <- paste0("proof", seq_along(control$values))
      row <- list(values = stats::setNames(control$values, columns))
      if (lexical) {
        decoded <- .oba_ac_json_parse(jsonlite::toJSON(
          row, auto_unbox = TRUE, null = "null", digits = NA
        ))
        row <- list(values = .oba_ac_get(decoded, "values", TRUE))
      }
      cohort <- list(
        id = "proof", unit = if (control$kind == "status-any") "1" else "%",
        members = lapply(columns, function(column) list(column = column))
      )
      config <- list(
        lexical = lexical, group = "airside",
        proof = list(kind = control$kind, cohort = cohort)
      )
      actual <- .oba_ac_proof(row, config, list(operationSpeedThreshold = 20))
      expect_identical(actual, control$expected)
    }
  }
})
