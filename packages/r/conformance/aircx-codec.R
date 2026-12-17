# Fixture-only decimal addition/calendar projection. No native clock or detector calls.
aircx_fixture_unsigned <- function(a, b) {
  aa <- rev(utf8ToInt(a) - 48L)
  bb <- rev(utf8ToInt(b) - 48L)
  count <- max(length(aa), length(bb))
  length(aa) <- length(bb) <- count
  aa[is.na(aa)] <- 0L
  bb[is.na(bb)] <- 0L
  out <- integer(count + 1L)
  carry <- 0L
  for (i in seq_len(count)) {
    value <- aa[i] + bb[i] + carry
    out[i] <- value %% 10L
    carry <- value %/% 10L
  }
  out[count + 1L] <- carry
  while (length(out) > 1L && tail(out, 1L) == 0L) out <- head(out, -1L)
  intToUtf8(rev(out) + 48L)
}

aircx_fixture_subtract <- function(a, b) {
  aa <- rev(utf8ToInt(a) - 48L)
  bb <- rev(utf8ToInt(b) - 48L)
  length(bb) <- length(aa)
  bb[is.na(bb)] <- 0L
  borrow <- 0L
  for (i in seq_along(aa)) {
    value <- aa[i] - bb[i] - borrow
    borrow <- as.integer(value < 0L)
    aa[i] <- value + borrow * 10L
  }
  stopifnot(borrow == 0L)
  while (length(aa) > 1L && tail(aa, 1L) == 0L) aa <- head(aa, -1L)
  intToUtf8(rev(aa) + 48L)
}

aircx_fixture_add <- function(a, b) {
  negative_a <- startsWith(a, "-")
  negative_b <- startsWith(b, "-")
  aa <- if (negative_a) substring(a, 2L) else a
  bb <- if (negative_b) substring(b, 2L) else b
  if (negative_a == negative_b) {
    result <- aircx_fixture_unsigned(aa, bb)
    negative <- negative_a
  } else {
    greater <- nchar(aa) > nchar(bb) || (nchar(aa) == nchar(bb) && aa >= bb)
    result <- if (greater) aircx_fixture_subtract(aa, bb) else aircx_fixture_subtract(bb, aa)
    negative <- if (greater) negative_a else negative_b
  }
  paste0(if (negative && result != "0") "-" else "", result)
}

aircx_fixture_digits <- function(value, width = 1L) {
  points <- integer()
  repeat {
    points <- c(as.integer(value %% 10) + 48L, points)
    value <- floor(value / 10)
    if (value == 0) break
  }
  intToUtf8(c(rep(48L, max(0L, width - length(points))), points))
}

aircx_fixture_tick <- function(row, get) {
  tick <- get(row, "epochMicroseconds")
  if (!is.null(tick)) {
    return(get(tick))
  }
  text <- get(get(row, "timestampUtc"))
  pattern <- paste0(
    "\\A([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})",
    "(?:[.]([0-9]+))?(?:Z|[+]00:00)\\z"
  )
  fields <- regmatches(text, regexec(pattern, text, perl = TRUE))[[1L]]
  if (length(fields) != 8L) stop("invalid original AIRCx fixture UTC clock")
  fraction <- fields[8L]
  if (nchar(fraction) > 6L && grepl("[1-9]", substring(
    fraction,
    7L
  ))) {
    stop("submicrosecond fixture")
  }
  micros <- as.integer(paste0(substr(fraction, 1L, 6L), paste0(rep("0", max(
    0L,
    6L - nchar(fraction)
  )), collapse = "")))
  values <- as.integer(fields[2:7])
  year <- values[1L]
  leap <- function(year) year %% 4L == 0L && (year %% 100L != 0L || year %% 400L == 0L)
  days <- 0
  if (year > 1L) for (y in seq_len(year - 1L)) days <- days + if (leap(y)) 366 else 365
  months <- c(31L, if (leap(year)) 29L else 28L, 31L, 30L, 31L, 30L, 31L, 31L, 30L, 31L, 30L, 31L)
  if (values[2L] > 1L) for (month in seq_len(values[2L] - 1L)) days <- days + months[month]
  seconds <- (((days + values[3L] - 1 - 719162) * 24 + values[4L]) * 60 + values[5L]) * 60 +
    values[6L]
  base <- paste0(aircx_fixture_digits(abs(seconds)), "000000")
  if (seconds < 0) base <- paste0("-", base)
  aircx_fixture_add(sub("^(-?)0+$", "0", base), aircx_fixture_digits(micros))
}
