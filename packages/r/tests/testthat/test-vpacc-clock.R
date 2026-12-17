vp_clock_controls <- function() {
  jsonlite::fromJSON(test_path("fixtures/vpacc/clock.json"), simplifyVector = FALSE)
}

vp_bits_value <- function(bits) {
  starts <- seq(1L, 15L, by = 2L)
  bytes <- as.raw(vapply(starts, function(i) strtoi(substr(bits, i, i + 1L), 16L), 0L))
  readBin(bytes, "double", n = 1L, size = 8L, endian = "big")
}

test_that("independently frozen binary64 coordinates own roundtrip and both neighbors", {
  for (record in vp_clock_controls()$binary64) {
    value <- vp_bits_value(record$bits)
    if (record$accepted) {
      tick <- .oba_vp_clock_binary(value, "/frame/timestamps/0")
      expect_identical(.oba_vp_int_decimal(tick), record$roundedTick, info = record$hex)
      projected <- lapply(-1:1, function(step) {
        .oba_vp_int_seconds(.oba_vp_int_add(tick, .oba_vp_int_small(step)))
      })
      bits <- vapply(projected, function(x) {
        paste0(format(writeBin(x, raw(), endian = "big")),
          collapse = ""
        )
      }, "")
      # Zero coordinate has no sign identity; adjacent projections remain distinct.
      if (value != 0) {
        expect_identical(unname(bits), unlist(record$projectionBits),
          info = record$hex
        )
      }
    } else {
      expect_error(.oba_vp_clock_binary(value, "/frame/timestamps/0"),
        class = "oba_vpacc_error",
        info = record$hex
      )
    }
  }
})

test_that("signed power-of-two rounding implements independently frozen ties-even", {
  for (record in vp_clock_controls()$roundEven) {
    rounded <- .oba_vp_int_shift(.oba_vp_int_small(as.double(record$numerator)), -1L)
    expect_identical(.oba_vp_int_decimal(rounded), record$expected)
  }
})

test_that("calendar clocks retain all years and exact fractional microticks", {
  records <- c(vp_clock_controls()$calendar, vp_clock_controls()$calendarEquivalent)
  for (record in records) {
    tick <- .oba_vp_clock_calendar(record$token, "/frame/timestamps/0")
    expect_identical(.oba_vp_int_decimal(tick), record$tick, info = record$token)
  }
  for (token in vp_clock_controls()$calendarRefusals) {
    expect_error(.oba_vp_clock_calendar(token, "/frame/timestamps/0"),
      class = "oba_vpacc_error",
      info = token
    )
  }
  expect_error(.oba_vp_clock_calendar("1970-01-01T00:00:00Z\n", "/frame/timestamps/0"),
    class = "oba_vpacc_error"
  )
})

test_that("grid admission uses exact deltas with mixed coordinate representations", {
  clock <- .oba_vp_clock(list("1970-01-01T00:00:00.000001Z", 60.000001))
  expect_identical(clock$steps, c(FALSE, TRUE))
  clock <- .oba_vp_clock(list("0001-01-01T00:00:00.000001Z", "0001-01-01T00:02:00.000001Z"))
  expect_identical(clock$steps, c(FALSE, FALSE))
  for (times in list(list(0, 0), list(0, 59), list(60, 0))) {
    condition <- tryCatch(.oba_vp_clock(times), oba_vpacc_error = identity)
    expect_s3_class(condition, "oba_vpacc_error")
    expect_identical(condition$path, "/frame/timestamps/1")
  }
})

test_that("lexical underflow preserves negative zero without R constant folding", {
  for (record in vp_clock_controls()$lexicalZero) {
    value <- .oba_vp_number(.oba_vp_json_parse(record$token), TRUE)
    expect_identical(
      paste0(format(writeBin(value, raw(), endian = "big")), collapse = ""),
      record$bits
    )
  }
})
