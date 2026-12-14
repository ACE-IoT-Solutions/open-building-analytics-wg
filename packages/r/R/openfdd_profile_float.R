.oba_source_finite <- function(value) {
  if (!is.numeric(value) || is.logical(value) || length(value) != 1 || !is.finite(value)) {
    .oba_source_error("invalid_number", "Expected a finite numeric binary64 value")
  }
  as.double(value)
}

.oba_source_big_power <- function(base, exponent) {
  result <- .oba_source_big("1")
  value <- .oba_source_big_small(base)
  while (exponent > 0) {
    if (exponent %% 2) {
      result <- .oba_source_big_mul(result, value)
    }
    exponent <- floor(exponent / 2)
    if (exponent > 0) {
      value <- .oba_source_big_mul(value, value)
    }
  }
  result
}

.oba_source_float_exact <- function(value) {
  value <- .oba_source_finite(value)
  if (value == 0) {
    return(.oba_source_num("0"))
  }
  bytes <- as.integer(writeBin(value, raw(), size = 8, endian = "little"))
  negative <- bytes[8] >= 128
  exponent <- (bytes[8] %% 128) * 16 + bytes[7] %/% 16
  mantissa <- (bytes[7] %% 16) * 2^48 + sum(bytes[1:6] * 256^(0:5))
  if (exponent > 0) {
    mantissa <- mantissa + 2^52
  }
  exponent <- if (exponent == 0) {
    -1074
  } else {
    exponent - 1023 - 52
  }
  coefficient <- .oba_source_big_small(mantissa)
  if (negative) {
    coefficient <- .oba_source_big_neg(coefficient)
  }
  if (exponent >= 0) {
    .oba_source_num(.oba_source_big_mul(coefficient, .oba_source_big_power(2, exponent)))
  } else {
    .oba_source_num(
      .oba_source_big_mul(coefficient, .oba_source_big_power(5, -exponent)),
      -exponent

    )
  }
}

.oba_source_literal_candidate <- function(coefficient, scale) {
  if (scale < 0) {
    .oba_source_num(.oba_source_big_pow10(coefficient, -scale))
  } else {
    .oba_source_num(coefficient, scale)
  }
}

.oba_source_shortest <- function(number) {
  exact <- .oba_source_float_exact(abs(number))
  order <- nchar(.oba_source_big_text(exact$c)) - exact$scale
  best <- NULL
  for (digits in 1:17) {
    scale <- digits - order
    shift <- exact$scale - scale
    rounded <- if (shift > 0) {
      .oba_source_big_round(
        exact$c,
        .oba_source_big_pow10(
          .oba_source_big("1"),
          shift

        ),
        even = TRUE
      )
    } else {
      .oba_source_big_pow10(exact$c, -shift)
    }
    distance <- NULL
    for (offset in c(0, -1, 1)) {
      coefficient <- .oba_source_big_add(rounded, .oba_source_big_small(offset))
      if (coefficient$s <= 0) {
        next
      }
      candidate <- .oba_source_literal_candidate(coefficient, scale)
      if (as.double(.oba_source_num_text(candidate)) != abs(number)) {
        next
      }
      difference <- .oba_source_num_sub(candidate, exact)
      difference$c <- .oba_source_big_abs(difference$c)
      better <- is.null(distance)
      if (!better) {
        comparison <- .oba_source_num_sub(difference, distance)$c$s
        better <- comparison < 0 || (
          comparison == 0 && coefficient$d[1] %% 2 ==
            0
        )
      }
      if (better) {
        distance <- difference
        best <- candidate
      }
    }
    if (!is.null(best)) {
      break
    }
  }
  if (is.null(best)) {
    .oba_source_error("literal_format", "No binary64 roundtrip literal")
  }
  text <- .oba_source_big_text(best$c)
  exponent <- nchar(text) - best$scale - 1
  text <- sub("0+$", "", text)
  if (exponent < -4 || exponent >= 16) {
    mantissa <- paste0(
      substr(text, 1, 1),
      if (nchar(text) > 1) {
        paste0(".", substring(text, 2))
      } else {
        ""
      }
    )
    text <- paste0(
      mantissa,
      "e",
      if (exponent < 0) {
        "-"
      } else {
        "+"
      },
      sprintf("%02.0f", abs(exponent))
    )
  } else {
    point <- exponent + 1
    if (point <= 0) {
      text <- paste0("0.", strrep("0", -point), text)
    } else if (point < nchar(text)) {
      text <- paste0(substr(text, 1, point), ".", substring(text, point + 1))
    } else {
      text <- paste0(text, strrep("0", point - nchar(text)))
    }
  }
  paste0(
    if (number < 0) {
      "-"
    } else {
      ""
    },
    text
  )
}

.oba_source_literal <- function(value) {
  number <- .oba_source_finite(value)
  integer <- number == floor(number)
  if (integer) {
    exact <- .oba_source_float_exact(number)
    coefficient <- .oba_source_big_divmod(
      exact$c,
      .oba_source_big_pow10(
        .oba_source_big("1"),
        exact$scale

      )
    )$q
    text <- .oba_source_big_text(coefficient)
  } else {
    text <- .oba_source_shortest(number)
  }
  kind <- "numeric"
  if (integer) {
    value_big <- .oba_source_big(text)
    if (
      .oba_source_big_cmp(
        value_big,
        .oba_source_big("-2147483648")
      ) >= 0 && .oba_source_big_cmp(
        value_big,
        .oba_source_big("2147483647")

      ) <= 0
    ) {
      kind <- "integer"
    } else if (
      .oba_source_big_cmp(value_big, .oba_source_big("-9223372036854775808")) >=
        0 && .oba_source_big_cmp(value_big, .oba_source_big("9223372036854775807")) <=
        0
    ) {
      kind <- "bigint"
    }
  }
  list(text = text, kind = kind, numeric = .oba_source_num_parse(text))
}

.oba_source_integer_bound <- function(value, kind) {
  limit <- if (kind == "integer") {
    c("-2147483648", "2147483647")
  } else {
    c("-9223372036854775808", "9223372036854775807")
  }
  if (
    .oba_source_big_cmp(value, .oba_source_big(limit[1])) < 0 || .oba_source_big_cmp(
      value,
      .oba_source_big(limit[2])

    ) > 0
  ) {
    .oba_source_error("integer_out_of_range", "Source integer constant arithmetic overflow")
  }
  value
}

.oba_source_rss <- function(a, b, fan = NULL) {
  aa <- .oba_source_literal(a)
  bb <- .oba_source_literal(b)
  square <- function(literal) {
    value <- .oba_source_num_mul(literal$numeric, literal$numeric)
    if (literal$kind != "numeric") {
      .oba_source_integer_bound(value$c, literal$kind)
    }
    value
  }
  square_a <- square(aa)
  square_b <- square(bb)
  total <- .oba_source_num_add(square_a, square_b)
  if (aa$kind == "numeric" || bb$kind == "numeric") {
    result <- .oba_source_num_sqrt(total)
    if (!is.null(fan)) {
      result <- .oba_source_num_add(result, .oba_source_literal(fan)$numeric)
    }
    return(.oba_source_num_float(result))
  }
  kind <- if (aa$kind == "bigint" || bb$kind == "bigint") {
    "bigint"
  } else {
    "integer"
  }
  summed <- .oba_source_integer_bound(total$c, kind)
  result <- sqrt(as.double(.oba_source_big_text(summed)))
  if (!is.null(fan)) {
    result <- .oba_source_op(result, fan, "+")
  }
  result
}
