test_that("literal empty JSON object grammar survives lexical serialization", {
  controls <- jsonlite::fromJSON(test_path("fixtures/vpacc/empty-object-writer.json"),
    simplifyVector = FALSE
  )
  for (record in controls$cases) {
    input <- .oba_vp_json_parse(record$input)
    actual <- .oba_vp_json_write(input, TRUE)
    expect_identical(actual, record$expected, info = record$input)
    # A second decode must be valid JSON, preserving object/array/null identity.
    decoded <- .oba_vp_json_parse(actual)
    expected <- .oba_vp_json_parse(record$expected)
    expect_identical(decoded, expected, info = record$input)
  }
})
