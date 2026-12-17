# Exact binary64 JSON text; dormant until source review and primitive proof.
.oba_vp_decimal_multiply <- function(limbs, factor, carry = 0) {
  out <- numeric(length(limbs))
  for (i in seq_along(limbs)) {
    value <- limbs[i] * factor + carry
    carry <- floor(value / 10000000)
    out[i] <- value - carry * 10000000
  }
  while (carry > 0) {
    next_carry <- floor(carry / 10000000)
    out <- c(out, carry - next_carry * 10000000)
    carry <- next_carry
  }
  out
}

.oba_vp_decimal_power <- function(limbs, exponent, factor, chunk, bulk) {
  while (exponent >= chunk) {
    limbs <- .oba_vp_decimal_multiply(limbs, bulk)
    exponent <- exponent - chunk
  }
  for (i in seq_len(exponent)) limbs <- .oba_vp_decimal_multiply(limbs, factor)
  limbs
}

.oba_vp_decimal_glyphs <- function(value, width = 0L) {
  points <- integer()
  repeat {
    quotient <- floor(value / 10)
    points <- c(as.integer(value - quotient * 10) + 48L, points)
    value <- quotient
    if (value == 0) break
  }
  if (length(points) < width) points <- c(rep(48L, width - length(points)), points)
  intToUtf8(points)
}

.oba_vp_decimal_digits <- function(limbs) {
  indices <- rev(seq_along(limbs))
  parts <- vapply(indices, function(index) {
    .oba_vp_decimal_glyphs(limbs[index], if (index == length(limbs)) 0L else 7L)
  }, "")
  paste0(parts, collapse = "")
}

.oba_vp_decimal_notation <- function(digits, scale) {
  count <- nchar(digits, type = "bytes")
  exponent <- count - scale - 1L
  if (exponent < -4L || exponent >= 17L) {
    coefficient <- substr(digits, 1L, 1L)
    if (count > 1L) coefficient <- paste0(coefficient, ".", substr(digits, 2L, count))
    return(paste0(
      coefficient, "e", if (exponent < 0L) "-" else "+",
      .oba_vp_decimal_glyphs(abs(exponent), 2L)
    ))
  }
  if (scale <= 0L) {
    return(paste0(digits, strrep("0", -scale)))
  }
  if (count > scale) {
    return(paste0(
      substr(digits, 1L, count - scale), ".",
      substr(digits, count - scale + 1L, count)
    ))
  }
  paste0("0.", strrep("0", scale - count), digits)
}

.oba_vp_decimal <- function(value) {
  if (!.oba_vp_real(value) || !is.finite(value)) stop("finite bare scalar required", call. = FALSE)
  bytes <- as.integer(writeBin(as.double(value), raw(), size = 8L, endian = "big"))
  negative <- bytes[1L] >= 128L
  if (value == 0) {
    return(if (negative) "-0.0" else "0")
  }
  exponent <- (bytes[1L] %% 128L) * 16L + bytes[2L] %/% 16L
  leading <- bytes[2L] %% 16L + if (exponent == 0L) 0L else 16L
  coefficient <- 0
  for (byte in c(leading, bytes[3:8])) {
    coefficient <- .oba_vp_decimal_multiply(coefficient, 256, byte)
  }
  power <- if (exponent == 0L) -1074L else exponent - 1023L - 52L
  scale <- max(0L, -power)
  if (power < 0L) {
    coefficient <- .oba_vp_decimal_power(coefficient, -power, 5, 8L, 390625)
  } else {
    coefficient <- .oba_vp_decimal_power(coefficient, power, 2, 20L, 1048576)
  }
  digits <- .oba_vp_decimal_digits(coefficient)
  reduced <- sub("0+$", "", digits)
  scale <- scale - (nchar(digits, type = "bytes") - nchar(reduced, type = "bytes"))
  paste0(if (negative) "-" else "", .oba_vp_decimal_notation(reduced, scale))
}
