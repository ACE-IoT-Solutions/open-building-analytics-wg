test_that("original unoccupied no-data calendar retains its hand-required quality flag", {
  path <- test_path("fixtures/aircx/_generated/f.json")
  expect_identical(
    digest::digest(file = path, algo = "sha256"),
    "763fe91aa6f487f9826d8be5471c44862c968841875a390c6a02169fe8f26e3a"
  )
  value <- .oba_ac_json_parse(readBin(path, "raw", n = file.info(path)$size))
  request <- .oba_ac_get(value, "request", TRUE)
  result <- .oba_ac_evaluate(
    .oba_ac_character(.oba_ac_get(request, "conditionId", TRUE)),
    .oba_ac_get(request, "frame", TRUE), .oba_ac_get(request, "aircx_binding", TRUE),
    .oba_ac_get(request, "parameters", TRUE), TRUE
  )
  expect_length(result$completedRecords, 1L)
  record <- result$completedRecords[[1L]]
  expect_identical(record$reason, "no_unoccupied_data")
  expect_identical(record$calendar$qualityIssues, list("no_unoccupied_data"))
  expect_identical(record$metrics$unoccupiedRunPercent$reason, "unobserved")
})
