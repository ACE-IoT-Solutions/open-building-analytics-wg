s6_wire_literals <- function() {
  path <- test_path("..", "fixtures", "screening-wire", "literal-controls.json")
  .oba_ac_json_parse(readBin(path, "raw", n = file.info(path)$size))
}

s6_wire_refusal <- function(value, code, path) {
  error <- tryCatch(force(value), oba_screening_error = identity)
  expect_s3_class(error, "oba_screening_error")
  fields <- unclass(error)
  expect_identical(fields[["code", exact = TRUE]], code)
  expect_true(.oba_ac_equal(fields[["path", exact = TRUE]], path))
}

test_that("S6 CSV scanner matches preimplementation source-dialect literals", {
  for (control in .oba_ac_array(.oba_s6_wire_get(s6_wire_literals(), "csv"), TRUE)) {
    text <- .oba_s6_wire_get(control, "text")
    reader <- .oba_s6_wire_csv_reader(.oba_ac_utf8_bytes(.oba_ac_points(text, TRUE)))
    expected <- .oba_ac_array(.oba_s6_wire_get(control, "records"), TRUE)
    for (record in expected) {
      actual <- reader$read_record()
      wanted <- .oba_ac_array(record, TRUE)
      expect_length(actual, length(wanted))
      for (i in seq_along(wanted)) {
        expect_identical(.oba_ac_points(actual[[i]], TRUE), .oba_ac_points(wanted[[i]], TRUE))
      }
    }
    expect_null(reader$read_record())
  }
})

test_that("S6 CSV counts decoded characters and retains the source field limit", {
  reader <- .oba_s6_wire_csv_reader(paste(rep("x", 131072L), collapse = ""))
  expect_length(.oba_ac_points(reader$read_record()[[1L]], TRUE), 131072L)
  reader <- .oba_s6_wire_csv_reader(paste(rep("x", 131073L), collapse = ""))
  s6_wire_refusal(reader$read_record(), "invalid_input", "/csv")
  s6_wire_refusal(
    .oba_s6_wire_csv_input("\ufefftimestamp_utc,x\n"), "invalid_input", "/columns"
  )
})

test_that("S6 deferred clocks retain integer tokens beyond binary64", {
  packet <- s6_wire_literals()
  for (control in .oba_ac_array(.oba_s6_wire_get(packet, "clocks"), TRUE)) {
    tick <- .oba_s6_wire_tick(.oba_s6_wire_get(control, "timestamp"), 1L)
    expected <- .oba_ac_character(.oba_s6_wire_get(control, "tick"), TRUE, ascii = TRUE)
    expect_identical(.oba_source_big_text(tick), expected)
  }
  for (control in .oba_ac_array(.oba_s6_wire_get(packet, "invalidClockTokens"), TRUE)) {
    kind <- .oba_s6_wire_get(control, "kind")
    token <- .oba_ac_character(.oba_s6_wire_get(control, "valueToken"), TRUE)
    stamp <- .oba_ac_json_parse(paste0('{"kind":', .oba_ac_quote(kind), ',"value":', token, "}"))
    code <- if (.oba_ac_equal(kind, "Utc")) "timestamp_precision" else "invalid_timestamp"
    s6_wire_refusal(.oba_s6_wire_tick(stamp, 1L), code, "/rows/0/timestamp_utc")
  }
})

test_that("S6 number, boolean, CP string and missing cell kinds stay distinct", {
  expect_equal(.oba_s6_wire_cell(.oba_ac_json_parse("1")), 1)
  for (text in c("true", "false", "null", '"1"', '"\\u0001"', "[]", "{}", "1e999")) {
    expect_true(is.na(.oba_s6_wire_cell(.oba_ac_json_parse(text))))
  }
  expect_identical(1 / .oba_s6_wire_cell(.oba_ac_json_parse("-0")), -Inf)
  expect_identical(1 / .oba_s6_wire_cell(.oba_s6_wire_csv_number(
    .oba_ac_string(utf8ToInt("-0"))
  )), -Inf)
  expect_null(.oba_s6_wire_csv_number(.oba_ac_string(utf8ToInt("true"))))
  expect_equal(.oba_s6_wire_cell(.oba_s6_wire_csv_number(
    .oba_ac_string(c(28L, 49L, 29L))
  )), 1)
})

test_that("S6 scalar UTF8 and shadowed invalid JSON strings are validated", {
  for (text in c('{"x":"\\ud800","x":1}', '"\\udfff"', "[1,]")) {
    s6_wire_refusal(.oba_s6_wire_parse(text, "/request"), "invalid_input", "/request")
  }
  s6_wire_refusal(
    .oba_s6_wire_parse(as.raw(c(192L, 128L)), "/request"),
    "invalid_input", "/request"
  )
  value <- .oba_s6_wire_parse('"\\u0000\\ud83d\\ude00"', "/request")
  expect_identical(.oba_ac_points(value, TRUE), c(0L, 128512L))
  value <- .oba_s6_wire_parse('{"a":null,"\\u0061":2}', "/request")
  expect_equal(.oba_s6_wire_cell(.oba_s6_wire_get(value, "a")), 2)
  expect_equal(.oba_s6_wire_cell(.oba_s6_wire_parse(
    structure("2", class = "json"), "/request"
  )), 2)
  forged <- structure(list(token = "2"), class = "oba_aircx_number")
  s6_wire_refusal(.oba_s6_wire_parse(forged, "/request"), "invalid_input", "/request")
  expect_silent(.oba_s6_wire_parse(paste0(strrep("[", 127L), strrep("]", 127L)), "/request"))
  s6_wire_refusal(.oba_s6_wire_parse(
    paste0(strrep("[", 128L), strrep("]", 128L)),
    "/request"
  ), "invalid_input", "/request")
})

test_that("S6 NUL identities and pointer keys remain owned codepoints", {
  definition <- .oba_s6_definition("openfdd.ahu-ducthi")
  roles <- vapply(definition$roles$required, function(x) x$name, "")
  mapping <- paste0('"', roles, '":"', roles, '"', collapse = ",")
  text <- paste0(
    '{"equipmentId":"\\u0000","resolvedProofProvenance":"p\\u0000",',
    '"sourceRoleColumns":{', mapping, "}}"
  )
  binding <- .oba_s6_wire_binding(definition, .oba_ac_json_parse(text))
  expect_identical(.oba_ac_points(.oba_s6_wire_get(binding, "equipmentId"), TRUE), 0L)
  key <- .oba_ac_string(c(47L, 0L, 126L))
  path <- .oba_s6_wire_pointer("/params", key)
  expect_identical(.oba_ac_points(path, TRUE), c(47L, utf8ToInt("params/~1"), 0L, 126L, 48L))
  expect_match(.oba_ac_quote(path), "\\\\u0000")
})

test_that("S6 configuration refusals precede forcing CSV bytes", {
  touched <- FALSE
  s6_wire_refusal(
    .oba_s6_wire_csv(
      "openfdd.ahu-ducthi",
      {
        touched <- TRUE
        stop("CSV must remain lazy")
      },
      '{"params":{"unknown\\u0000":1},"screeningBinding":null}'
    ),
    "invalid_parameter", .oba_ac_string(c(utf8ToInt("/params/unknown"), 0L))
  )
  expect_false(touched)
})
