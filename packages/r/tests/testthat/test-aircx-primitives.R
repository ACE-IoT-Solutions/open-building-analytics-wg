ac_literals <-
  function() {
    jsonlite::fromJSON(test_path("fixtures/aircx/primitive-controls.json"),
      simplifyVector = FALSE
    )
  }

ac_bits <- function(text) {
  starts <- seq.int(1L, nchar(text), by = 2L)
  bytes <- as.raw(strtoi(substring(text, starts, starts + 1L), base = 16L))
  readBin(bytes, "double", n = 1L, size = 8L, endian = "big")
}

ac_refusal <- function(expression, code, path) {
  error <- tryCatch(force(expression), oba_aircx_error = identity)
  expect_s3_class(error, "oba_aircx_error")
  expect_identical(.oba_ac_envelope(error), list(error = list(code = code, path = path)))
}

test_that("AIRCx wire bits and exact rational duration comparisons match frozen literals", {
  controls <- ac_literals()
  for (control in controls$floatHex) {
    expect_identical(
      .oba_ac_hex(ac_bits(control$bits)),
      control$hex
    )
  }
  for (control in controls$durations) {
    expect_equal(.oba_ac_duration(
      .oba_ac_i_parse(control$ticks),
      ac_bits(control$secondsBits)
    ), control$comparison)
  }
})

test_that("AIRCx exact calendar coordinates retain microseconds and reject before truncation", {
  controls <- ac_literals()
  for (control in controls$utc) {
    tick <- .oba_ac_utc_tick(control$text, FALSE, "/clock")
    expect_identical(.oba_ac_i_decimal(tick), control$ticks)
  }
  for (text in controls$invalidUtc) {
    ac_refusal(
      .oba_ac_utc_tick(text, FALSE, "/clock"),
      "invalid_timestamp", "/clock"
    )
  }
  for (text in controls$invalidTicks) {
    ac_refusal(
      .oba_ac_tick_text(text, FALSE, "/clock"),
      "invalid_timestamp", "/clock"
    )
  }
  for (text in controls$unsupportedTicks) {
    ac_refusal(.oba_ac_tick_text(
      text, FALSE,
      "/clock"
    ), "unsupported_clock", "/clock")
  }
})

test_that("AIRCx lexical kinds, scalar points and deferred numeric lexemes stay distinct", {
  controls <- ac_literals()
  for (control in controls$json) {
    value <- .oba_ac_json_parse(control$text)
    kind <- if (.oba_ac_object(value, TRUE)) {
      "object"
    } else if (!is.null(.oba_ac_array(value, TRUE))) {
      "array"
    } else if (.oba_ac_owned(value, "oba_aircx_number", TRUE)) {
      "number"
    } else {
      "string"
    }
    expect_identical(kind, control$kind)
  }
  expect_identical(.oba_ac_json_write(.oba_ac_json_parse("{}")), "{}")
  expect_identical(.oba_ac_json_write(.oba_ac_json_parse("[]")), "[]")
  expect_identical(.oba_ac_json_write(.oba_ac_json_parse("[null]")), "[null]")
  expect_identical(.oba_ac_json_write(.oba_ac_json_parse("1e999")), "1e999")
  expect_equal(.oba_ac_number(.oba_ac_get(
    .oba_ac_json_parse('{"a":1,"\\u0061":2}'), "a",
    TRUE
  ), TRUE), 2)
  nul <- .oba_ac_string(c(97L, 0L))
  value <- .oba_ac_json_parse('{"a\\u0000":null}')
  expect_true(.oba_ac_has(value, nul, TRUE))
  expect_null(.oba_ac_get(value, nul, TRUE))
  expect_identical(.oba_ac_points(.oba_ac_json_parse('"\\ud83d\\ude00"'), TRUE), 128512L)
  expect_identical(.oba_ac_points(.oba_ac_json_parse('"\\u0000"'), TRUE), 0L)
  for (text in controls$invalidJson) {
    ac_refusal(
      .oba_ac_json_parse(text), "invalid_shape",
      "/request"
    )
  }
  for (hex in controls$invalidJsonHex) {
    starts <- seq.int(1L, nchar(hex), by = 2L)
    bytes <- as.raw(strtoi(substring(hex, starts, starts + 1L), base = 16L))
    ac_refusal(.oba_ac_json_parse(bytes), "invalid_shape", "/request")
  }
  for (control in controls$depth) {
    empty <- control$terminal == "empty-object"
    arrays <- control$containers - if (empty) 1L else 0L
    text <- paste0(
      paste0(rep("[", arrays), collapse = ""), if (empty) "{}" else "0",
      paste0(rep("]", arrays), collapse = "")
    )
    if (control$accept) {
      expect_silent(.oba_ac_json_parse(text))
    } else {
      ac_refusal(.oba_ac_json_parse(text), "invalid_shape", "/request")
    }
  }
})

test_that("AIRCx unavailable and unknown selectors never force payloads", {
  for (id in .oba_ac_ids()) {
    if (.oba_ac_capability(.oba_ac_card(id), id)) {
      expect_error(.oba_ac_generic(id), class = "oba_aircx_batch_only")
      next
    }
    expect_identical(
      oba_run_aircx(
        id, stop("frame forced"), stop("binding forced"),
        stop("parameters forced")
      ),
      list(error = list(code = "not_implemented", path = "/conditionId"))
    )
    expect_identical(
      oba_run_aircx_json(id, stop("request forced")),
      '{"error":{"code":"not_implemented","path":"/conditionId"}}'
    )
  }
  expect_identical(
    oba_run_aircx("aircx.air.unknown", stop("frame forced"), stop("binding forced")),
    list(error = list(code = "unknown_rule", path = "/conditionId"))
  )
  unavailable <- setdiff(.oba_ac_ids(), .oba_ac_available_rules())
  if (length(unavailable)) {
    expect_error(.oba_ac_generic(unavailable[1L]),
      class =
        "oba_not_implemented"
    )
  }
})
