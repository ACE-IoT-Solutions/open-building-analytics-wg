test_that("AIRCx static admission follows the fourteen frozen priority controls", {
  directory <- test_path("fixtures/aircx/_generated/static-priority")
  ledger <- jsonlite::fromJSON(file.path(directory, "controls.json"), simplifyVector = FALSE)
  expect_length(ledger$cases, 14L)
  for (control in ledger$cases) {
    path <- file.path(directory, control$path)
    expect_identical(digest::digest(file = path, algo = "sha256"), control$sha256)
    value <- .oba_ac_json_parse(readBin(path, "raw", n = file.info(path)$size))
    request <- .oba_ac_get(value, "request", TRUE)
    id <- .oba_ac_character(.oba_ac_get(request, "conditionId", TRUE))
    actual <- tryCatch(.oba_ac_configure(
      id, .oba_ac_get(request, "aircx_binding", TRUE),
      .oba_ac_get(request, "parameters", TRUE), TRUE
    ), oba_aircx_error = .oba_ac_envelope)
    expected <- .oba_ac_get(.oba_ac_get(value, "expected", TRUE), "error", TRUE)
    expect_identical(actual$error$code, .oba_ac_character(.oba_ac_get(expected, "code", TRUE)))
    expect_identical(actual$error$path, .oba_ac_character(.oba_ac_get(expected, "path", TRUE)))
  }
})
