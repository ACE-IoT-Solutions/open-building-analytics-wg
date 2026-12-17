vp_peer_controls <- function() {
  jsonlite::fromJSON(test_path("fixtures/vpacc/peer-repairs.json"), simplifyVector = FALSE)
}

test_that("Root's explicit Unicode25 nonblank predicate keeps raw identities intact", {
  for (record in vp_peer_controls()$nonblank) {
    original <- record$text
    expect_identical(.oba_vp_nonblank(original), record$expected, info = paste(record$points,
      collapse = ","
    ))
    expect_identical(original, record$text)
  }
  binding <- list(
    policyId = .oba_vp_policy(), channel = "vpacc.airflow", hardwareId = "\u00a0",
    structural = list(pressureIndependent = FALSE),
    occupancyEncoding = list(kind = "boolean"),
    roles = NULL, calibration = NULL
  )
  error <- tryCatch(.oba_vp_evaluate("vpacc.airflow", stop("frame forced"), binding),
    oba_vpacc_error = identity
  )
  expect_s3_class(error, "oba_vpacc_error")
  expect_identical(error$code, "invalid_binding")
  expect_identical(error$path, "/vpaccBinding/hardwareId")
  expect_identical(binding$hardwareId, "\u00a0")
})

test_that("exact lookup preserves empty names, duplicate-last values and explicit null", {
  parsed <- .oba_vp_json_parse(vp_peer_controls()$emptyKey$wire)
  array <- .oba_vp_get(parsed, "")
  expect_length(array, 1L)
  expect_identical(.oba_vp_number(array[[1L]], TRUE), 1)
  null <- .oba_vp_json_parse(vp_peer_controls()$emptyKey$singleNull)
  expect_true("" %in% .oba_vp_keys(null))
  expect_null(.oba_vp_required(null, "", "invalid_configuration", "/test"))
  expect_identical(.oba_vp_json_write(null), vp_peer_controls()$emptyKey$roundtrip)
  expect_identical(.oba_vp_get(stats::setNames(list(7), ""), ""), 7)
})

test_that("aligned unused empty-name columns retain the independently frozen empty frame", {
  case <- jsonlite::fromJSON(test_path("fixtures/vpacc/peer-empty-case.json"),
    simplifyVector = FALSE
  )
  registry <- .oba_vp_registry("vpacc.airflow")
  columns <- stats::setNames(rep(list(list()), length(registry$roles)), unname(registry$roles))
  baseline <- list(timestamps = list(), equipment_ids = list(), columns = columns)
  extended <- baseline
  extended$columns <- c(columns, stats::setNames(list(list()), ""))
  before <- extended
  original <- .oba_vp_evaluate("vpacc.airflow", baseline, case$vpaccBinding, case$params)
  actual <- .oba_vp_evaluate("vpacc.airflow", extended, case$vpaccBinding, case$params)
  expect_identical(actual, original) # transport regression, separate frozen expected is retained
  expect_identical(extended, before)
  frame <- data.frame(timestamp_utc = character(), equipment_id = character(), check.names = FALSE)
  for (key in unname(registry$roles)) frame[[key]] <- numeric()
  frame[ncol(frame) + 1L] <- list(numeric())
  names(frame)[ncol(frame)] <- ""
  expect_true("" %in% names(.oba_vp_dataframe(frame)$columns))
  expect_length(.oba_vp_get(.oba_vp_dataframe(frame)$columns, ""), 0L)
  csv <- 'timestamp_utc,equipment_id,""\n1970-01-01T00:00:00Z,own-terminal,7\n'
  path <- tempfile(fileext = ".csv")
  writeLines(csv, path, useBytes = TRUE)
  decoded <- .oba_vp_csv(path)
  expect_identical(.oba_vp_get(decoded$columns, ""), list(7))
})

test_that("typed missing names refuse while empty names remain members", {
  bad <- stats::setNames(list(0), NA_character_)
  controls <- vp_peer_controls()$typedMissingNames
  expressions <- list(
    function() .oba_vp_params(bad),
    function() .oba_vp_common(bad, "vpacc.airflow", .oba_vp_registry("vpacc.airflow")),
    function() {
      .oba_vp_frame(
        list(columns = bad), .oba_vp_registry("vpacc.airflow"),
        "own-terminal"
      )
    },
    function() {
      frame <- data.frame(x = 0)
      names(frame) <- NA_character_
      .oba_vp_dataframe(frame)
    }
  )
  for (i in seq_along(controls)) {
    condition <- tryCatch(expressions[[i]](), oba_vpacc_error = identity)
    expect_s3_class(condition, "oba_vpacc_error")
    expect_identical(condition$code, controls[[i]]$code)
    expect_identical(condition$path, controls[[i]]$path)
  }
  expect_true(.oba_vp_object(stats::setNames(list(0), "")))
})
