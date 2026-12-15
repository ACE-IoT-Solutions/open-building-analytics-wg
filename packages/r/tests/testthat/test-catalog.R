test_that("catalog and actual native dispatch include the admitted Source family", {
  native <- oba_rules()
  catalog <- oba_catalog()
  expect_length(native, 31L)
  apar <- sprintf("apar.r%02d", 1:28)
  vpacc <- paste0("vpacc.", c("airflow", "zone-temperature", "reheat-differential"))
  expect_length(catalog, 87L)
  unitary <- c(sprintf("g36.fcu.fc%02d", 1:5), sprintf("g36.szvav.fc%02d", 2:15))
  screening <- paste0("openfdd.", c(
    "ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1"
  ))
  expect_setequal(setdiff(catalog, native), c(apar, vpacc, unitary, screening))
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


test_that("VPACC metadata refuses before input or commissioning preprocessing", {
  for (id in paste0("vpacc.", c("airflow", "zone-temperature", "reheat-differential"))) {
    card <- oba_describe(id)
    expect_identical(card$pipeline$vpacc$policyId, "oba-vpacc-6964-corrected-60s-v1")
    expect_identical(card$implementations$r$status, "not_implemented")
    expect_error(oba_run(id, NULL, list(bad = TRUE)), class = "oba_not_implemented")
  }
})


test_that("unitary metadata refuses before input or conditional binding preprocessing", {
  ids <- c(sprintf("g36.fcu.fc%02d", 1:5), sprintf("g36.szvav.fc%02d", 2:15))
  for (id in ids) {
    card <- oba_describe(id)
    expect_identical(card$pipeline$unitary$policyId, "oba-g36-fcu-sz-60s-v1")
    expect_identical(card$implementations$r$status, "not_implemented")
    expect_error(oba_run(id, NULL, list(bad = TRUE)), class = "oba_not_implemented")
  }
})


test_that("separate source screening metadata stays unavailable before input", {
  ids <- paste0("openfdd.", c(
    "ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1"
  ))
  for (id in ids) {
    card <- oba_describe(id)
    expect_identical(card$specVersion, "0.4.0")
    expect_identical(
      card$pipeline$sourceScreening$id,
      "openfdd-ahu-screening-postgres-16b34032-v1"
    )
    expect_identical(card$implementations$r$status, "not_implemented")
    expect_error(oba_run(id, NULL, list(bad = TRUE)), class = "oba_not_implemented")
  }
})
