.oba_source_big_norm <- function(digits, sign = 1) {
  while (length(digits) > 1 && utils::tail(digits, 1) == 0) digits <- utils::head(digits, -1)
  list(d = as.double(digits), s = if (length(digits) == 1 && digits[1] == 0) 0 else sign)
}

.oba_source_big <- function(text) {
  if (is.list(text) && all(c("d", "s") %in% names(text))) {
    return(text)
  }
  if (
    !is.character(text) || length(text) != 1 || !grepl("^[+-]?[0-9]+$", text) || grepl(
      "[^+0-9-]",
      text

    ) || nchar(text) > 4100
  ) {
    .oba_source_error("invalid_integer", "Expected bounded exact decimal integer text")
  }
  sign <- if (substr(text, 1, 1) == "-") {
    -1
  } else {
    1
  }
  text <- sub("^[+-]", "", text)
  ends <- seq(nchar(text), 1, by = -4)
  digits <- vapply(
    ends,
    function(last) as.double(substr(text, max(1, last - 3), last)),
    0

  )
  .oba_source_big_norm(digits, sign)
}

.oba_source_big_text <- function(value) {
  value <- .oba_source_big(value)
  digits <- rev(value$d)
  result <- paste0(
    format(digits[1], scientific = FALSE, trim = TRUE),
    paste(
      sprintf(
        "%04.0f",
        digits[-1]

      ),
      collapse = ""
    )
  )
  paste0(
    if (value$s < 0) {
      "-"
    } else {
      ""
    },
    result
  )
}

.oba_source_big_abs <- function(value) {
  value$s <- abs(value$s)
  value
}

.oba_source_big_neg <- function(value) {
  value$s <- -value$s
  value
}

.oba_source_big_cmp_abs <- function(a, b) {
  if (length(a$d) != length(b$d)) {
    return(sign(length(a$d) - length(b$d)))
  }
  for (i in rev(seq_along(a$d))) {
    if (a$d[i] != b$d[i]) {
      return(sign(a$d[i] - b$d[i]))
    }
  }
  0
}

.oba_source_big_cmp <- function(a, b) {
  if (a$s != b$s) {
    return(sign(a$s - b$s))
  }
  a$s * .oba_source_big_cmp_abs(a, b)
}

.oba_source_big_add <- function(a, b) {
  if (!a$s) {
    return(b)
  }
  if (!b$s) {
    return(a)
  }
  if (a$s != b$s) {
    comparison <- .oba_source_big_cmp_abs(a, b)
    if (!comparison) {
      return(.oba_source_big("0"))
    }
    if (comparison < 0) {
      return(.oba_source_big_add(b, a))
    }
    out <- a$d
    borrow <- 0
    for (i in seq_along(out)) {
      value <- out[i] - if (i <= length(b$d)) {
        b$d[i]
      } else {
        0
      }
      value <- value - borrow
      borrow <- as.double(value < 0)
      out[i] <- value + borrow * 10000
    }
    return(.oba_source_big_norm(out, a$s))
  }
  n <- max(length(a$d), length(b$d))
  out <- numeric(n + 1)
  carry <- 0
  for (i in seq_len(n)) {
    value <- carry + if (i <= length(a$d)) {
      a$d[i]
    } else {
      0
    }
    value <- value + if (i <= length(b$d)) {
      b$d[i]
    } else {
      0
    }
    out[i] <- value %% 10000
    carry <- floor(value / 10000)
  }
  out[n + 1] <- carry
  .oba_source_big_norm(out, a$s)
}

.oba_source_big_sub <- function(a, b) .oba_source_big_add(a, .oba_source_big_neg(b))

.oba_source_big_mul <- function(a, b) {
  if (!a$s || !b$s) {
    return(.oba_source_big("0"))
  }
  out <- numeric(length(a$d) + length(b$d) + 1)
  for (i in seq_along(a$d)) {
    carry <- 0
    for (j in seq_along(b$d)) {
      k <- i + j - 1
      value <- out[k] + a$d[i] * b$d[j] + carry
      out[k] <- value %% 10000
      carry <- floor(value / 10000)
    }
    k <- i + length(b$d)
    while (carry > 0) {
      value <- out[k] + carry
      out[k] <- value %% 10000
      carry <- floor(value / 10000)
      k <- k + 1
    }
  }
  .oba_source_big_norm(out, a$s * b$s)
}

.oba_source_big_small <- function(value) {
  .oba_source_big(
    format(value, scientific = FALSE, trim = TRUE, digits = 22, decimal.mark = ".")
  )
}

.oba_source_big_pow10 <- function(a, exponent) {
  if (exponent < 0 || exponent > 16383 || exponent != floor(exponent)) {
    .oba_source_error("numeric_profile_limit", "Unsupported decimal power")
  }
  value <- .oba_source_big_mul(a, .oba_source_big_small(10^(exponent %% 4)))
  .oba_source_big_norm(c(rep(0, exponent %/% 4), value$d), value$s)
}

.oba_source_big_divmod <- function(a, b) {
  if (!b$s) {
    .oba_source_error("division_by_zero", "Exact integer division by zero")
  }
  sign <- a$s * b$s
  a <- .oba_source_big_abs(a)
  b <- .oba_source_big_abs(b)
  quotient <- numeric(length(a$d))
  remainder <- .oba_source_big("0")
  for (i in rev(seq_along(a$d))) {
    remainder <- .oba_source_big_norm(c(a$d[i], remainder$d))
    low <- 0
    high <- 9999
    while (low < high) {
      middle <- floor((low + high + 1) / 2)
      product <- .oba_source_big_mul(b, .oba_source_big_small(middle))
      if (.oba_source_big_cmp_abs(product, remainder) <= 0) {
        low <- middle
      } else {
        high <- middle - 1
      }
    }
    quotient[i] <- low
    remainder <- .oba_source_big_sub(
      remainder,
      .oba_source_big_mul(b, .oba_source_big_small(low))
    )
  }
  list(q = .oba_source_big_norm(quotient, sign), r = remainder)
}

.oba_source_big_round <- function(a, b, even = FALSE) {
  result <- .oba_source_big_divmod(a, b)
  comparison <- .oba_source_big_cmp_abs(
    .oba_source_big_mul(result$r, .oba_source_big("2")),
    .oba_source_big_abs(b)

  )
  up <- comparison > 0 || (comparison == 0 && (!even || result$q$d[1] %% 2 == 1))
  if (up) {
    result$q <- .oba_source_big_add(
      result$q,
      .oba_source_big_small(
        if (
          a$s * b$s <
            0
        ) {
          -1
        } else {
          1
        }
      )
    )
  }
  result$q
}

.oba_source_big_sqrt <- function(a) {
  if (a$s < 0) {
    .oba_source_error("numeric_sqrt_negative", "Negative exact square root")
  }
  if (!a$s) {
    return(a)
  }
  n <- nchar(.oba_source_big_text(a))
  value <- .oba_source_big_pow10(.oba_source_big("1"), ceiling(n / 2))
  repeat {
    next_value <- .oba_source_big_divmod(
      .oba_source_big_add(
        value,
        .oba_source_big_divmod(
          a,
          value

        )$q
      ),
      .oba_source_big("2")
    )$q
    if (.oba_source_big_cmp(next_value, value) >= 0) {
      return(value)
    }
    value <- next_value
  }
}
