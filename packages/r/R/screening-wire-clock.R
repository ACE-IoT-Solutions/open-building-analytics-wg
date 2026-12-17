.oba_s6_wire_tick <- function(stamp, index) {
  path <- paste0("/rows/", index - 1L, "/timestamp_utc")
  fail <- function(message) .oba_s6_wire_error("invalid_timestamp", message, path)
  if (!.oba_s6_wire_shape(stamp, c("kind", "value"))) {
    fail("Expected an explicit tagged source clock")
  }
  kind <- .oba_ac_character(.oba_s6_wire_get(stamp, "kind"), TRUE, ascii = TRUE)
  value <- .oba_s6_wire_get(stamp, "value")
  tryCatch(
    {
      if (identical(kind, "Utc")) {
        text <- .oba_ac_character(value, TRUE, ascii = TRUE)
        if (is.null(text)) fail("Expected complete explicit UTC ISO text")
        return(.oba_source_clock_parse(text))
      }
      if (identical(kind, "Seconds")) {
        number <- .oba_s6_wire_cell(value)
        if (!is.finite(number)) fail("Expected a finite numeric source clock")
        return(.oba_source_clock_float(number))
      }
      if (
        !identical(kind, "Microseconds") ||
          !.oba_ac_owned(value, "oba_aircx_number", TRUE)
      ) {
        fail("Expected an explicit source clock kind and matching value")
      }
      token <- unclass(value)[["token", exact = TRUE]]
      # Never project integer tokens through binary64 (including outside 2^53).
      if (
        !grepl("\\A-?(0|[1-9][0-9]*)\\z", token, perl = TRUE) ||
          nchar(token) > 19L
      ) {
        fail("Expected an exact bounded microsecond integer token")
      }
      tick <- .oba_source_big(token)
      if (
        .oba_source_big_cmp(tick, .oba_source_big("-62135596800000000")) < 0 ||
          .oba_source_big_cmp(tick, .oba_source_big("253402300799999999")) > 0
      ) {
        fail("Microsecond clock is outside the source UTC calendar")
      }
      tick
    },
    oba_source_error = function(e) {
      fields <- unclass(e)
      code <- fields[["code", exact = TRUE]]
      if (identical(code, "invalid_number")) code <- "invalid_timestamp"
      .oba_s6_wire_error(code, fields[["message", exact = TRUE]], path)
    }
  )
}
