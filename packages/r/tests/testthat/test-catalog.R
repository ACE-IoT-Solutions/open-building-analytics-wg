test_that("catalog and actual native dispatch include the admitted Source family", {
  native <- oba_rules()
  catalog <- oba_catalog()
  expect_length(native, 31L)
  expect_length(catalog, 31L)
  expect_setequal(native, catalog)
  for (id in sprintf("openfdd.fc%d", 1:15)) {
    card <- oba_describe(id)
    expect_identical(card$pipeline$profile$id, "openfdd-postgres-16b34032-v1")
    expected <- if (isTRUE(card$implementations$r$status %in% c("implemented", "verified"))) {
      "oba_source_error"
    } else {
      "oba_not_implemented"
    }
    expect_error(oba_run(id, NULL, list(), streaming = TRUE), class = expected)
  }
})
