# Literal expectations follow the adopted transport policy, not decoder outputs.
vp_codec_refusal <- function(expression, code = "invalid_configuration", path = "") {
  actual <- tryCatch(force(expression), oba_vpacc_error = identity)
  expect_s3_class(actual, "oba_vpacc_error")
  expect_identical(actual$code, code)
  expect_identical(.oba_vp_json_write(actual$path), .oba_vp_json_write(path))
  invisible(actual)
}

test_that("owned strings retain NUL, scalar pairs and exact codepoints", {
  for (text in c('"\\u0000"', '"a\\u0000b"')) {
    value <- .oba_vp_json_parse(text)
    expect_identical(.oba_vp_json_write(value), text)
    expect_false(.oba_vp_string(value))
    expect_true(.oba_vp_string(value, TRUE))
  }
  nul <- .oba_vp_json_parse('"\\u0000"')
  expect_identical(.oba_vp_text_points(nul), 0L)
  expect_false(.oba_vp_text_equal(nul, ""))
  expect_false(.oba_vp_text_equal(nul, "\\u0000"))
  expect_true(.oba_vp_nonblank(nul, TRUE))
  expect_identical(.oba_vp_json_parse('"\\ud83d\\ude00"'), intToUtf8(128512L))
  expect_false(.oba_vp_text_equal(.oba_vp_json_parse('"e\\u0301"'), intToUtf8(233L)))
})

test_that("owned keys retain duplicate identity, null presence and pointers", {
  value <- .oba_vp_json_parse('{"\\u0000":1,"\\\\u0000":2,"\\u0000":null,"":3}')
  nul <- .oba_vp_json_parse('"\\u0000"')
  expect_true(.oba_vp_object(value, TRUE))
  expect_false(.oba_vp_object(value))
  expect_length(.oba_vp_key_list(value, TRUE), 3L)
  expect_true(.oba_vp_has(value, nul, TRUE))
  expect_null(.oba_vp_get(value, nul, TRUE))
  expect_identical(.oba_vp_number(.oba_vp_get(value, "\\u0000", TRUE), TRUE), 2)
  expect_identical(.oba_vp_number(.oba_vp_get(value, "", TRUE), TRUE), 3)
  expect_identical(.oba_vp_json_write(value, TRUE), '{"\\u0000":null,"\\\\u0000":2,"":3}')
  extras <- .oba_vp_json_parse('{"z":0,"a/b~\\u0000":0}')
  error <- tryCatch(.oba_vp_params(extras, TRUE), oba_vpacc_error = identity)
  expect_identical(error$code, "invalid_parameter")
  expect_identical(.oba_vp_json_write(error$path), '"/params/a~1b~0\\u0000"')
  expect_identical(
    .oba_vp_text_points(.oba_vp_ordered_keys(extras, TRUE)[[1L]]),
    c(97L, 47L, 98L, 126L, 0L)
  )
})

test_that("every lexical string is scalar-valid even when later shadowed", {
  invalid <- c(
    '"\\ud800"', '"\\udc00"', '"\\ud800x"', '"\\ud800\\ud800"',
    '{"x":"\\ud800","x":null}', '{"x":{"k":"\\udc00"},"x":0}', '{"\\ud800":0}'
  )
  for (text in invalid) vp_codec_refusal(.oba_vp_json_parse(text))
  for (bytes in list(
    c(255L), c(192L, 128L), c(237L, 160L, 128L),
    c(244L, 144L, 128L, 128L), c(239L, 187L, 191L, 123L, 125L)
  )) {
    vp_codec_refusal(.oba_vp_json_parse(as.raw(bytes)))
  }
  for (bytes in list(0L, c(110L, 117L, 108L, 108L, 0L), c(48L, 0L), 1L)) {
    vp_codec_refusal(.oba_vp_json_parse(as.raw(bytes)))
  }
  expect_null(.oba_vp_json_parse(as.raw(c(110L, 117L, 108L, 108L, 9L))))
  vp_codec_refusal(.oba_vp_json_parse(as.raw(c(34L, 0L, 34L))))
})

test_that("127 containers include root and empty while scalars cost zero", {
  for (depth in c(126L, 127L, 128L, 129L)) {
    for (empty in c(FALSE, TRUE)) {
      array <- paste0(strrep("[", depth), if (empty) "" else "0", strrep("]", depth))
      object <- paste0(strrep('{"k":', depth), if (empty) "{}" else "0", strrep("}", depth))
      if (depth <= 127L) {
        expect_silent(.oba_vp_json_parse(array))
      } else {
        vp_codec_refusal(.oba_vp_json_parse(array))
      }
      if (depth + as.integer(empty) <= 127L) {
        expect_silent(.oba_vp_json_parse(object))
      } else {
        vp_codec_refusal(.oba_vp_json_parse(object))
      }
    }
  }
})

test_that("transport representation does not weaken typed metadata guards", {
  carrier <- jsonlite::toJSON(list(coverageFloor = TRUE), auto_unbox = TRUE)
  expect_identical(.oba_vp_json_parse(carrier), .oba_vp_json_parse(unclass(carrier)))
  vp_codec_refusal(
    .oba_vp_params(list(coverageFloor = carrier)), "invalid_parameter",
    "/params/coverageFloor"
  )
  for (tag in c("latin1", "bytes")) {
    marked <- rawToChar(as.raw(c(34L, 233L, 34L)))
    Encoding(marked) <- tag
    vp_codec_refusal(.oba_vp_json_parse(marked))
  }
  vp_codec_refusal(.oba_vp_json_parse(structure("{}", class = "unrelated")))
  vp_codec_refusal(.oba_vp_json_parse(structure(charToRaw("{}"), class = "json")))
})

test_that("owned NUL hardware matches exactly and clock errors keep their phase", {
  hardware <- .oba_vp_json_parse('"own\\u0000terminal"')
  registry <- .oba_vp_registry("vpacc.airflow")
  frame <-
    .oba_vp_json_parse(paste0(
      '{"timestamps":["bad"],"equipment_ids":["own\\u0000terminal"],',
      '"columns":{"terminal_air_volume_flow_rate":[null],',
      '"terminal_active_air_volume_flow_rate_setpoint":[null],',
      '"terminal_occupied_operation_status":[false],',
      '"ignored\\u0000column":["\\u0000"]}}'
    ))
  actual <- .oba_vp_frame(frame, registry, hardware, TRUE)
  vp_codec_refusal(
    .oba_vp_clock(actual$timestamps, TRUE), "invalid_timestamp",
    "/frame/timestamps/0"
  )
  vp_codec_refusal(
    .oba_vp_frame(frame, registry, "ownterminal", TRUE), "invalid_binding",
    "/frame/equipment_ids/0"
  )
  vp_codec_refusal(
    .oba_vp_clock_coordinate(hardware, "/frame/timestamps/0", TRUE),
    "invalid_timestamp", "/frame/timestamps/0"
  )
})

vp_codec_poison <- function(expression) {
  generics <- c("[[", "[[", "Ops", "as.character", "format", "length", "length")
  classes <- c(
    "oba_vp_wire_string", "oba_vp_wire_object", rep("oba_vp_wire_string", 4L),
    "oba_vp_wire_object"
  )
  hooks <- paste(generics, classes, sep = ".")
  table <- get(".__S3MethodsTable__.", envir = asNamespace("base"), inherits = FALSE)
  present <- vapply(hooks, exists, FALSE, envir = table, inherits = FALSE)
  originals <- lapply(seq_along(hooks), function(i) {
    if (present[i]) get(hooks[i], envir = table, inherits = FALSE) else NULL
  })
  on.exit(for (i in seq_along(hooks)) {
    if (present[i]) {
      assign(hooks[i], originals[[i]], envir = table)
    } else {
      rm(
        list = hooks[i],
        envir = table
      )
    }
  }, add = TRUE)
  counter <- new.env(parent = emptyenv())
  counter$hits <- 0L
  poison <- function(...) {
    counter$hits <- counter$hits + 1L
    stop("S3 poison method invoked")
  }
  for (i in seq_along(hooks)) {
    base::registerS3method(generics[i], classes[i], poison, envir = asNamespace("base"))
  }
  consumer <- new.env(parent = environment(.oba_vp_json_parse))
  consumer$wire_string <- structure(list(points = c(65L, 0L)), class = "oba_vp_wire_string")
  consumer$wire_object <- structure(list(keys = list("x"), values = list(1)),
    class = "oba_vp_wire_object"
  )
  unsafe <- list(
    quote(wire_string[[1L]]), quote(wire_object[[1L]]),
    quote(wire_string == wire_string),
    quote(as.character(wire_string)), quote(format(wire_string)), quote(length(wire_string)),
    quote(length(wire_object))
  )
  snapshots <- integer()
  for (probe in unsafe) {
    counter$hits <- 0L
    actual <- tryCatch(eval(probe, envir = consumer), error = identity)
    expect_s3_class(actual, "error")
    expect_identical(counter$hits, 1L)
    if (!inherits(actual, "error") || !identical(
      conditionMessage(actual),
      "S3 poison method invoked"
    ) ||
      counter$hits != 1L) {
      stop("S3 positive control did not reach the intended poison hook")
    }
    snapshots <- c(snapshots, counter$hits)
  }
  expect_identical(snapshots, rep(1L, 7L))
  counter$hits <- 0L
  force(expression)
  expect_identical(counter$hits, 0L)
  invisible(list(positive = snapshots, safe = counter$hits))
}

test_that("typed forged classes and owned lexical values never call S3 poison hooks", {
  vp_codec_poison({
    forged <- structure(list(keys = list("coverageFloor"), values = list(0)),
      class = "oba_vp_wire_object"
    )
    vp_codec_refusal(.oba_vp_params(forged), "invalid_parameter", "/params")
    binding <- list(
      policyId = .oba_vp_policy(), channel = "vpacc.airflow",
      hardwareId = structure(list(points = c(65L, 0L)), class = "oba_vp_wire_string")
    )
    vp_codec_refusal(
      .oba_vp_common(binding, "vpacc.airflow", .oba_vp_registry("vpacc.airflow")),
      "invalid_binding", "/vpaccBinding/hardwareId"
    )
    value <- .oba_vp_json_parse('"\\u0000"')
    expect_identical(.oba_vp_text_points(value), 0L)
    expect_identical(.oba_vp_json_write(value), '"\\u0000"')
    object <- .oba_vp_json_parse('{"\\u0000":null}')
    expect_true(.oba_vp_has(object, value, TRUE))
    expect_null(.oba_vp_get(object, value, TRUE))
    expect_identical(.oba_vp_json_write(object), '{"\\u0000":null}')
  })
})
