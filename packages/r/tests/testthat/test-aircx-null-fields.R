test_that("original hand primary and companion outputs retain required null reasons", {
  directory <- test_path("fixtures/aircx/_generated/n")
  ledger <- jsonlite::fromJSON(file.path(directory, "controls.json"), simplifyVector = FALSE)
  expect_length(ledger$controls, 3L)
  for (control in ledger$controls) {
    path <- file.path(directory, control$path)
    expect_identical(digest::digest(file = path, algo = "sha256"), control$sha256)
    fixture <- .oba_ac_json_parse(readBin(path, "raw", n = file.info(path)$size))
    request <- .oba_ac_get(fixture, "request", TRUE)
    result <- .oba_ac_evaluate(
      .oba_ac_character(.oba_ac_get(request, "conditionId", TRUE)),
      .oba_ac_get(request, "frame", TRUE), .oba_ac_get(request, "aircx_binding", TRUE),
      .oba_ac_get(request, "parameters", TRUE), TRUE
    )
    value <- .oba_ac_json_parse(.oba_ac_json_write(result))
    for (key in .oba_ac_array(.oba_ac_get(fixture, "nullPath", TRUE), TRUE)) {
      if (.oba_ac_owned(key, "oba_aircx_number", TRUE)) {
        value <- .oba_ac_array(value, TRUE)[[.oba_ac_number(key, TRUE) + 1L]]
      } else {
        expect_true(.oba_ac_has(value, key, TRUE))
        value <- .oba_ac_get(value, key, TRUE)
      }
    }
    expect_null(value)
  }
})
