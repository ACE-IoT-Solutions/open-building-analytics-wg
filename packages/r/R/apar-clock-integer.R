.oba_apar_digits <- function(x) {
  value <- sub("^0+", "", x)
  if (nzchar(value)) value else "0"
}

.oba_apar_digits_compare <- function(a, b) {
  a <- .oba_apar_digits(a)
  b <- .oba_apar_digits(b)
  if (nchar(a) != nchar(b)) {
    return(sign(nchar(a) - nchar(b)))
  }
  if (identical(a, b)) 0 else if (a < b) -1 else 1
}

.oba_apar_digits_add <- function(a, b) {
  a <- rev(utf8ToInt(a) - 48L)
  b <- rev(utf8ToInt(b) - 48L)
  n <- max(length(a), length(b))
  length(a) <- length(b) <- n
  a[is.na(a)] <- b[is.na(b)] <- 0L
  result <- integer(n + 1L)
  carry <- 0L
  for (i in seq_len(n)) {
    total <- a[i] + b[i] + carry
    result[i] <- total %% 10L
    carry <- total %/% 10L
  }
  result[n + 1L] <- carry
  .oba_apar_digits(paste(rev(result), collapse = ""))
}

.oba_apar_digits_subtract <- function(a, b) {
  # Caller establishes a>=b; all arithmetic here is on decimal single digits.
  a <- rev(utf8ToInt(a) - 48L)
  b <- rev(utf8ToInt(b) - 48L)
  length(b) <- length(a)
  b[is.na(b)] <- 0L
  borrow <- 0L
  for (i in seq_along(a)) {
    value <- a[i] - b[i] - borrow
    borrow <- as.integer(value < 0L)
    a[i] <- if (borrow == 1L) value + 10L else value
  }
  .oba_apar_digits(paste(rev(a), collapse = ""))
}

.oba_apar_clock_align <- function(a, b) {
  scale <- max(a$scale, b$scale)
  list(
    a = paste0(a$digits, strrep("0", scale - a$scale)),
    b = paste0(b$digits, strrep("0", scale - b$scale)), scale = scale
  )
}

.oba_apar_clock_compare <- function(a, b) {
  if (a$negative != b$negative) {
    return(if (a$negative) -1 else 1)
  }
  aligned <- .oba_apar_clock_align(a, b)
  comparison <- .oba_apar_digits_compare(aligned$a, aligned$b)
  if (a$negative) -comparison else comparison
}

.oba_apar_clock_plus60 <- function(value) {
  amount <- paste0("60", strrep("0", value$scale))
  if (!value$negative) {
    value$digits <- .oba_apar_digits_add(value$digits, amount)
  } else if (.oba_apar_digits_compare(value$digits, amount) >= 0) {
    value$digits <- .oba_apar_digits_subtract(value$digits, amount)
  } else {
    value$digits <- .oba_apar_digits_subtract(amount, value$digits)
    value$negative <- FALSE
  }
  if (value$digits == "0") value$negative <- FALSE
  value
}
