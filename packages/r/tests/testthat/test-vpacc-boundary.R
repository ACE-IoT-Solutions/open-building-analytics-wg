vp_omitted_binding <- function() {
  list(
    policyId = .oba_vp_policy(), channel = "vpacc.airflow", hardwareId = "own-terminal",
    structural = list(pressureIndependent = FALSE), occupancyEncoding = list(kind = "boolean"),
    roles = NULL, calibration = NULL
  )
}

vp_refusal <- function(expression, code, path) {
  condition <- tryCatch(force(expression), oba_vpacc_error = identity)
  expect_s3_class(condition, "oba_vpacc_error")
  expect_identical(condition$code, code)
  expect_identical(condition$path, path)
}

vp_available_binding <- function() {
  binding <- vp_omitted_binding()
  binding$structural$pressureIndependent <- TRUE
  binding$roles <- list(
    flow = list(unit = "m³/s", column = "terminal_air_volume_flow_rate"),
    flowSetpoint = list(
      unit = "m³/s",
      column = "terminal_active_air_volume_flow_rate_setpoint"
    ),
    occupied = list(unit = "1", column = "terminal_occupied_operation_status")
  )
  binding$calibration <- list(
    hardwareId = "own-terminal", channel = "vpacc.airflow",
    errorDefinition = "signed-flow-minus-active-target-v1",
    quantity = "volumeFlowRate", unit = "m³/s", cadenceSeconds = 60,
    mu = 0, sigma = 1, kPlus = 0, kMinus = 0, hPlus = 1, hMinus = 1,
    provenance = list(
      kind = "educational-hand-fixture",
      trainingInterval = "no real training data",
      estimator = "literal boundary-only choices"
    )
  )
  binding
}

test_that("unknown selector and unavailable metadata precede lazy payloads", {
  vp_refusal(
    oba_run_vpacc(
      "vpacc.unknown", stop("frame forced"), stop("binding forced"),
      stop("params forced")
    ),
    "unknown_rule", "/ruleId"
  )
  for (id in .oba_vp_ids()) {
    if (!.oba_r_admitted(oba_describe(id))) {
      expect_error(
        oba_run_vpacc(
          id, stop("frame forced"), stop("binding forced"),
          stop("params forced")
        ),
        class = "oba_not_implemented"
      )
      expect_error(oba_run_vpacc_json(id, stop("request forced")), class = "oba_not_implemented")
      expect_error(oba_run(id, stop("data forced"), stop("params forced")),
        class = "oba_not_implemented"
      )
      expect_error(oba_run_with_diagnostics(id, stop("data forced"), stop("params forced")),
        class = "oba_not_implemented"
      )
    }
  }
})

test_that("structural omission defers every conditional payload", {
  actual <- .oba_vp_evaluate("vpacc.airflow", stop("frame forced"), vp_omitted_binding())
  expect_identical(names(actual), c("policyId", "raw", "confirmed", "diagnostics", "summary"))
  expect_identical(actual$summary, list(
    status = "not_applicable",
    reason = "structural_unavailable",
    faultSeconds = 0, coveredSeconds = 0, activeSeconds = 0
  ))
  expect_length(actual$raw, 0L)
  expect_length(actual$diagnostics, 17L)
  expect_length(actual$diagnostics$error, 0L)
})

test_that("predeclared native boundary controls retain deterministic priorities", {
  guards <- jsonlite::fromJSON(test_path("fixtures/vpacc/boundary.json"), simplifyVector = FALSE)
  expected <- stats::setNames(guards, vapply(guards, `[[`, "", "id"))
  check <- function(id, expression) {
    record <- expected[[id, exact = TRUE]]
    vp_refusal(expression, record$code, record$path)
  }
  binding <- vp_omitted_binding()
  check("params-array", .oba_vp_evaluate("vpacc.airflow", NULL, binding, .oba_vp_json_parse("[]")))
  check("params-bad-floor-before-extra", .oba_vp_evaluate(
    "vpacc.airflow", NULL, binding,
    list(extra = 1, coverageFloor = TRUE)
  ))
  check("params-escaped-extra", .oba_vp_evaluate("vpacc.airflow", NULL, binding, list("a/b~c" = 1)))
  check("binding-array", .oba_vp_evaluate("vpacc.airflow", NULL, .oba_vp_json_parse("[]")))
  bad <- binding
  bad$policyId <- 1
  bad$channel <- FALSE
  check("policy-before-channel", .oba_vp_evaluate("vpacc.airflow", NULL, bad))
  bad <- binding
  bad$channel <- FALSE
  bad$hardwareId <- 3
  check("channel-before-hardware", .oba_vp_evaluate("vpacc.airflow", NULL, bad))
  bad <- binding
  bad$hardwareId <- 3
  check("numeric-hardware", .oba_vp_evaluate("vpacc.airflow", NULL, bad))
  bad <- binding
  bad$structural$pressureIndependent <- 0
  check("logical-structural-required", .oba_vp_evaluate("vpacc.airflow", NULL, bad))
  bad <- binding
  bad$occupancyEncoding$kind <- 1
  bad$roles <- NULL
  check("encoding-before-roles", .oba_vp_evaluate("vpacc.airflow", NULL, bad))
  bad <- binding
  bad$roles <- NULL
  bad$calibration <- NULL
  check("roles-presence-before-calibration", .oba_vp_evaluate("vpacc.airflow", NULL, bad))
  bad <- binding
  bad$calibration <- NULL
  bad[["a/b~c"]] <- 1
  check("calibration-presence-before-extra", .oba_vp_evaluate("vpacc.airflow", NULL, bad))
  bad <- binding
  bad[["a/b~c"]] <- 1
  check("outer-extra-before-structural-return", .oba_vp_evaluate("vpacc.airflow", NULL, bad))
  check("forged-number-is-not-real", .oba_vp_params(list(coverageFloor = structure("0",
                                                      class = "oba_vp_number_token"
                                                    ))))
  bad <- vp_available_binding()
  bad$roles$flow$unit <- "L/s"
  bad$calibration$sigma <- 0
  check("deferred-roles-before-sigma", .oba_vp_evaluate("vpacc.airflow", stop("frame forced"), bad))
})

test_that("lexical kinds, duplicate last value and private number objects remain distinct", {
  parsed <- .oba_vp_json_parse(paste0(
    '{"x":1e999,"x":-1e-999,',
    '"object":{"$serde_json::private::Number":"0"},"array":[]}'
  ))
  expect_identical(.oba_vp_number(parsed$x, TRUE), -abs(as.double("0")))
  expect_true(.oba_vp_object(parsed$object))
  expect_true(is.na(.oba_vp_number(parsed$object, TRUE)))
  expect_false(.oba_vp_object(parsed$array))
  expect_true(.oba_vp_object(.oba_vp_json_parse("{}")))
  for (text in c("NaN", "{} []", "01", "[1,]", '{"x":}', '{"x":1,}')) {
    vp_refusal(.oba_vp_json_parse(text), "invalid_configuration", "")
  }
  expect_identical(.oba_vp_json_write(list(x = -abs(as.double("0")))), '{"x":-0.0}')
  expect_identical(.oba_vp_json_write(list(x = list(), y = NULL)), '{"x":[],"y":null}')
})

test_that("CSV keeps quoted empty records distinct from blank physical lines", {
  expect_identical(.oba_vp_csv_records('a,b\n\n""\n,\n'), list(c("a", "b"), "", c("", "")))
  expect_identical(.oba_vp_csv_records('a,b\r\n"a,b","x""y"\r\n'), list(c("a", "b"), c(
    "a,b",
    'x"y'
  )))
  expect_identical(.oba_vp_csv_cell("FALSE"), FALSE)
  expect_identical(.oba_vp_csv_cell(" 0"), " 0")
  expect_null(.oba_vp_csv_cell("1e999"))
})
