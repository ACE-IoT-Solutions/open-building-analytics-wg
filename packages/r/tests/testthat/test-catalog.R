test_that("catalog and actual native dispatch include the admitted Source family", {
  native <- oba_rules()
  catalog <- oba_catalog()
  expect_length(native, 31L)
  apar <- sprintf("apar.r%02d", 1:28)
  expect_length(catalog, 59L)
  expect_setequal(setdiff(catalog, native), apar)
  expect_true(all(native %in% catalog))
  for (id in sprintf("openfdd.fc%d", 1:15)) {
    card <- oba_describe(id)
    expect_identical(card$pipeline$profile$id, "openfdd-postgres-16b34032-v1")
    expected <- if (.oba_r_admitted(card)) {
      "oba_source_error"
    } else {
      "oba_not_implemented"
    }
    expect_error(oba_run(id, NULL, list(), streaming = TRUE), class = expected)
  }
})


test_that("APAR0.4 metadata does not advertise a native R kernel", {
  for (id in sprintf("apar.r%02d", 1:28)) {
    card <- oba_describe(id)
    expect_identical(card$specVersion, "0.4.0")
    expect_identical(card$pipeline$apar$policyId, "oba-apar-table-v1")
    expect_identical(card$implementations$r$status, "not_implemented")
    expect_error(oba_run(id, NULL, list(bad = TRUE)), class = "oba_not_implemented")
  }
})
