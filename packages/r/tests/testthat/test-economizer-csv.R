test_that("ECON CSV framing keeps its own independently frozen source dialect", {
  packet <- .oba_ac_json_parse(readBin(
    test_path("..", "fixtures", "economizer", "csv-literal-controls.json"), "raw",
    n = file.info(test_path("..", "fixtures", "economizer", "csv-literal-controls.json"))$size
  ))
  for (control in .oba_ac_array(.oba_ac_get(packet, "controls", TRUE), TRUE)) {
    csv <- .oba_ac_get(control, "csv", TRUE)
    if (is.null(csv)) next
    bytes <- .oba_ac_utf8_bytes(.oba_ac_points(csv, TRUE))
    code <- .oba_ac_character(.oba_ac_get(control, "expectedCode", TRUE), TRUE)
    actual <- tryCatch(.oba_econ_csv_frame(bytes), oba_economizer_error = base::identity)
    if (!is.null(code)) {
      expect_s3_class(actual, "oba_economizer_error")
      expect_identical(unclass(actual)$code, code)
      next
    }
    expect_false(inherits(actual, "oba_economizer_error"))
    rows <- .oba_ac_get(control, "expectedRows", TRUE)
    if (!is.null(rows)) {
      expect_length(
        .oba_ac_array(.oba_ac_get(actual, "timestamps", TRUE), TRUE),
        .oba_ac_number(rows, TRUE)
      )
    }
    header <- .oba_ac_get(control, "expectedUnmappedColumn", TRUE)
    if (!is.null(header)) {
      expect_true(.oba_ac_has(.oba_ac_get(actual, "columns", TRUE), header, TRUE))
    }
    identity <- .oba_ac_get(control, "expectedEquipmentId", TRUE)
    if (!is.null(identity)) {
      expect_true(.oba_ac_equal(
        .oba_ac_array(.oba_ac_get(actual, "equipment_ids", TRUE), TRUE)[[1]], identity
      ))
    }
    points <- .oba_ac_array(.oba_ac_get(control, "expectedEquipmentCodepoints", TRUE), TRUE)
    if (!is.null(points)) {
      expect_identical(
        .oba_ac_points(
          .oba_ac_array(.oba_ac_get(actual, "equipment_ids", TRUE), TRUE)[[1]], TRUE
        ),
        as.integer(vapply(points, .oba_ac_number, 0, lexical = TRUE))
      )
    }
  }
})

test_that("ECON CSV numeric and field-limit controls retain source kinds", {
  negative_zero <- .oba_s6_wire_csv_number(.oba_ac_string(c(28L, 45L, 48L, 31L)))
  expect_identical(1 / .oba_ac_number(negative_zero, TRUE), -Inf)
  expect_null(.oba_s6_wire_csv_number(.oba_ac_string(1633L)))
  expect_length(.oba_s6_wire_csv_reader(strrep("x", 131072L))$read_record(), 1L)
  actual <- tryCatch(.oba_econ_csv_frame(paste0(
    "timestamp_utc,x\n",
    "2026-01-01T00:00:00Z,", strrep("x", 131073L)
  )), oba_economizer_error = base::identity)
  expect_s3_class(actual, "oba_economizer_error")
  expect_identical(unclass(actual)$code, "invalid_input")
})
