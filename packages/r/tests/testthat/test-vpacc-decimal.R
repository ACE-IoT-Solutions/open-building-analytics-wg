test_that("owned formatter retains independently frozen binary64 patterns", {
  controls <- jsonlite::fromJSON(test_path("fixtures/vpacc/_generated/exact-decimal-controls.json"),
    simplifyVector = FALSE
  )
  expect_identical(length(controls$cases), 85L)
  hex <- function(bytes) paste0(sprintf("%02x", as.integer(bytes)), collapse = "")
  for (record in controls$cases) {
    bits <- record$bits
    bytes <- as.raw(strtoi(substring(bits, seq.int(1L, 16L, 2L), seq.int(2L, 16L, 2L)), base = 16L))
    value <- readBin(bytes, "double", n = 1L, size = 8L, endian = "big")
    text <- .oba_vp_decimal(value)
    expect_true(grepl("^-?(0|[1-9][0-9]*)([.][0-9]+)?([eE][+-]?[0-9]+)?\\z", text, perl = TRUE),
      info = bits
    )
    number <- .oba_vp_number(.oba_vp_json_parse(text), TRUE)
    expect_identical(hex(writeBin(number, raw(), size = 8L, endian = "big")), bits)
  }
  # Independent simple decimal facts also protect ordinary JSON scalar spelling.
  expect_identical(.oba_vp_decimal(0), "0")
  expect_identical(.oba_vp_decimal(-abs(as.double("0"))), "-0.0")
  expect_identical(.oba_vp_decimal(1), "1")
  expect_identical(.oba_vp_decimal(-42), "-42")
  expect_identical(.oba_vp_decimal(0.125), "0.125")
  expect_error(.oba_vp_decimal(Inf), "finite bare scalar")
  expect_error(.oba_vp_decimal(TRUE), "finite bare scalar")
})
