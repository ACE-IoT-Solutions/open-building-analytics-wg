.oba_ac_i <- function(value = 0) .oba_vp_int_small(value)

.oba_ac_i_add <- function(a, b) .oba_vp_int_add(a, b)

.oba_ac_i_sub <- function(a, b) .oba_vp_int_subtract(a, b)

.oba_ac_i_cmp <- function(a, b) .oba_vp_int_compare(a, b)

.oba_ac_i_mul <- function(a, factor) .oba_vp_int_multiply(a, factor)

.oba_ac_i_shift <- function(a, power) {
  if (power < 0 || power != floor(power)) stop("Invalid owned AIRCx integer shift")
  .oba_vp_int_shift(a, power)
}

.oba_ac_i_parse <- function(text) {
  negative <- startsWith(text, "-")
  digits <- charToRaw(if (negative) substring(text, 2L) else text)
  result <- .oba_ac_i()
  for (digit in as.integer(digits) - 48L) {
    result <- .oba_ac_i_add(.oba_ac_i_mul(result, 10), .oba_ac_i(digit))
  }
  if (negative) result$sign <- -result$sign
  result
}

.oba_ac_i_decimal <- function(value) {
  negative <- value$sign < 0
  glyphs <- strsplit("0123456789", "", fixed = TRUE)[[1L]]
  result <- character()
  while (value$sign != 0) {
    divided <- .oba_vp_int_divide(value, 10)
    result <- c(glyphs[divided$remainder + 1L], result)
    value <- divided$quotient
  }
  if (!length(result)) {
    return("0")
  }
  paste0(if (negative) "-" else "", paste0(result, collapse = ""))
}

.oba_ac_digits <- function(value, width = 1L) {
  text <- .oba_ac_i_decimal(.oba_ac_i(value))
  paste0(paste0(rep("0", max(0L, width - nchar(text, type = "bytes"))), collapse = ""), text)
}

.oba_ac_i_small_value <- function(value) {
  result <- 0
  for (limb in rev(value$limbs)) result <- result * 16777216 + limb
  result * value$sign
}

.oba_ac_seconds_parts <- function(ticks) {
  divided <- .oba_vp_int_divide(ticks, 1000000)
  whole <- divided$quotient
  remainder <- divided$remainder
  if (ticks$sign < 0 && remainder != 0) {
    whole <- .oba_ac_i_sub(whole, .oba_ac_i(1))
    remainder <- 1000000 - remainder
  }
  list(seconds = .oba_ac_i_small_value(whole), micros = remainder)
}

.oba_ac_bits <- function(value) {
  bytes <- as.integer(writeBin(as.double(value), raw(), size = 8L, endian = "big"))
  mantissa <- bytes[2L] %% 16L
  for (part in bytes[3:8]) mantissa <- mantissa * 256 + part
  list(
    negative = bytes[1L] >= 128L,
    exponent = (bytes[1L] %% 128L) * 16L + floor(bytes[2L] / 16L), mantissa = mantissa
  )
}

.oba_ac_hex <- function(value) {
  if (!is.finite(value)) stop("Nonfinite owned AIRCx wire value")
  bits <- .oba_ac_bits(value)
  prefix <- if (bits$negative) "-" else ""
  if (bits$exponent == 0 && bits$mantissa == 0) {
    return(paste0(prefix, "0x0.0p+0"))
  }
  exponent <- if (bits$exponent == 0) -1022 else bits$exponent - 1023
  paste0(
    prefix, "0x", if (bits$exponent == 0) "0" else "1", ".",
    .oba_ac_hex_digits(bits$mantissa, 13L), "p", if (exponent < 0) "-" else "+",
    .oba_ac_digits(abs(exponent))
  )
}

.oba_ac_duration <- function(ticks, seconds) {
  bits <- .oba_ac_bits(seconds)
  coefficient <- bits$mantissa + if (bits$exponent == 0) 0 else 4503599627370496
  power <- if (bits$exponent == 0) -1074 else bits$exponent - 1075
  right <- .oba_ac_i_mul(.oba_ac_i(coefficient), 1000000)
  left <- ticks
  if (power >= 0) right <- .oba_ac_i_shift(right, power) else left <- .oba_ac_i_shift(left, -power)
  .oba_ac_i_cmp(left, right)
}

.oba_ac_tick_bounds <- function(tick, path) {
  if (.oba_ac_i_cmp(tick, .oba_ac_i_parse("-62135596800000000")) < 0 ||
        .oba_ac_i_cmp(tick, .oba_ac_i_parse("253402300799999999")) > 0) {
    .oba_ac_error("unsupported_clock", path)
  }
  tick
}

.oba_ac_tick_text <- function(value, lexical, path) {
  text <- .oba_ac_character(value, lexical, ascii = TRUE)
  if (is.null(text) || !grepl("\\A(0|-?[1-9][0-9]*)\\z", text, perl = TRUE)) {
    .oba_ac_error("invalid_timestamp", path)
  }
  if (nchar(text, type = "bytes") - as.integer(startsWith(text, "-")) > 18L) {
    .oba_ac_error("unsupported_clock", path)
  }
  .oba_ac_tick_bounds(.oba_ac_i_parse(text), path)
}
