test_that("catalog definitions do not imply native source kernels", {
  native <- oba_rules()
  catalog <- oba_catalog()
  expect_length(native, 16L)
  expect_length(catalog, 31L)
  expect_true(all(native %in% catalog))
  source <- paste0("openfdd.fc", seq_len(15L))
  expect_true(all(source %in% catalog))
  for (id in source) {
    card <- oba_describe(id)
    expect_identical(card$id, id)
    expect_identical(card$specVersion, "0.3.0")
    expect_identical(card$implementations$r$status, "not_implemented")
    expect_error(oba_run(id, NULL, list(not_a_parameter = TRUE)), class = "oba_not_implemented")
  }
})
