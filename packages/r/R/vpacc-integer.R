# Exact signed microticks. Limbs are little-endian base 2^24; every primitive
# product and carry remains an exactly represented integer below 2^53.
.oba_vp_int <- function(sign = 0, limbs = numeric()) {
  while (length(limbs) && tail(limbs, 1L) == 0) limbs <- head(limbs, -1L)
  list(sign = if (length(limbs)) sign else 0, limbs = limbs)
}

.oba_vp_int_small <- function(value) {
  sign <- sign(value)
  value <- abs(value)
  limbs <- numeric()
  while (value > 0) {
    limbs <- c(limbs, value %% 16777216)
    value <- floor(value / 16777216)
  }
  .oba_vp_int(sign, limbs)
}

.oba_vp_mag_compare <- function(a, b) {
  if (length(a) != length(b)) {
    return(sign(length(a) - length(b)))
  }
  for (i in rev(seq_along(a))) {
    if (a[i] != b[i]) {
      return(sign(a[i] - b[i]))
    }
  }
  0
}

.oba_vp_int_compare <- function(a, b) {
  if (a$sign != b$sign) {
    return(sign(a$sign - b$sign))
  }
  a$sign * .oba_vp_mag_compare(a$limbs, b$limbs)
}

.oba_vp_mag_add <- function(a, b) {
  count <- max(length(a), length(b))
  length(a) <- length(b) <- count
  a[is.na(a)] <- b[is.na(b)] <- 0
  out <- numeric(count)
  carry <- 0
  for (i in seq_len(count)) {
    value <- a[i] + b[i] + carry
    out[i] <- value %% 16777216
    carry <- floor(value / 16777216)
  }
  if (carry) out <- c(out, carry)
  out
}

.oba_vp_mag_subtract <- function(a, b) {
  length(b) <- length(a)
  b[is.na(b)] <- 0
  out <- numeric(length(a))
  borrow <- 0
  for (i in seq_along(a)) {
    value <- a[i] - b[i] - borrow
    borrow <- as.double(value < 0)
    out[i] <- value + borrow * 16777216
  }
  out
}

.oba_vp_int_add <- function(a, b) {
  if (!a$sign) {
    return(b)
  }
  if (!b$sign) {
    return(a)
  }
  if (a$sign == b$sign) {
    return(.oba_vp_int(a$sign, .oba_vp_mag_add(a$limbs, b$limbs)))
  }
  comparison <- .oba_vp_mag_compare(a$limbs, b$limbs)
  if (!comparison) {
    return(.oba_vp_int())
  }
  if (comparison > 0) {
    return(.oba_vp_int(a$sign, .oba_vp_mag_subtract(a$limbs, b$limbs)))
  }
  .oba_vp_int(b$sign, .oba_vp_mag_subtract(b$limbs, a$limbs))
}

.oba_vp_int_subtract <- function(a, b) {
  b$sign <- -b$sign
  .oba_vp_int_add(a, b)
}

.oba_vp_int_multiply <- function(a, factor) {
  if (!a$sign || factor == 0) {
    return(.oba_vp_int())
  }
  carry <- 0
  out <- numeric(length(a$limbs))
  for (i in seq_along(a$limbs)) {
    value <- a$limbs[i] * abs(factor) + carry
    out[i] <- value %% 16777216
    carry <- floor(value / 16777216)
  }
  while (carry > 0) {
    out <- c(out, carry %% 16777216)
    carry <- floor(carry / 16777216)
  }
  .oba_vp_int(a$sign * sign(factor), out)
}

.oba_vp_int_divide <- function(a, divisor) {
  out <- numeric(length(a$limbs))
  remainder <- 0
  for (i in rev(seq_along(a$limbs))) {
    value <- remainder * 16777216 + a$limbs[i]
    out[i] <- floor(value / divisor)
    remainder <- value %% divisor
  }
  list(quotient = .oba_vp_int(a$sign, out), remainder = remainder)
}

.oba_vp_int_shift <- function(a, exponent) {
  if (exponent >= 0) {
    while (exponent >= 24) {
      a <- .oba_vp_int(a$sign, c(0, a$limbs))
      exponent <- exponent - 24
    }
    return(.oba_vp_int_multiply(a, 2^exponent))
  }
  original_sign <- a$sign
  sticky <- FALSE
  last <- 0
  for (i in seq_len(-exponent)) {
    sticky <- sticky || last != 0
    divided <- .oba_vp_int_divide(a, 2)
    a <- divided$quotient
    last <- divided$remainder
  }
  odd <- length(a$limbs) && a$limbs[1L] %% 2 == 1
  if (last == 1 && (sticky || odd)) {
    a <- .oba_vp_int_add(a, .oba_vp_int_small(if (original_sign < 0) -1 else 1))
  }
  a
}

.oba_vp_int_decimal <- function(a) {
  if (!a$sign) {
    return("0")
  }
  negative <- a$sign < 0
  chunks <- character()
  while (a$sign) {
    divided <- .oba_vp_int_divide(a, 1000000)
    chunks <- c(sprintf("%06.0f", divided$remainder), chunks)
    a <- divided$quotient
  }
  chunks[1L] <- sub("^0+", "", chunks[1L])
  paste0(if (negative) "-" else "", paste0(chunks, collapse = ""))
}

.oba_vp_int_seconds <- function(a) {
  negative <- a$sign < 0
  divided <- .oba_vp_int_divide(a, 1000000)
  whole <- divided$quotient
  whole$sign <- abs(whole$sign)
  # One decimal-to-binary64 conversion; no whole+fraction double rounding.
  as.double(paste0(
    if (negative) "-" else "", .oba_vp_int_decimal(whole),
    ".", sprintf("%06.0f", divided$remainder)
  ))
}
