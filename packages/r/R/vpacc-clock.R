.oba_vp_clock_binary <- function(value, path) {
  if (!.oba_vp_real(value) || !is.finite(value)) .oba_vp_error("invalid_timestamp", path)
  if (value == 0) {
    return(.oba_vp_int())
  }
  bytes <- as.integer(writeBin(as.double(value), raw(), size = 8L, endian = "big"))
  negative <- bytes[1L] >= 128
  exponent <- (bytes[1L] %% 128) * 16 + bytes[2L] %/% 16
  mantissa <- bytes[2L] %% 16
  for (byte in bytes[3:8]) mantissa <- mantissa * 256 + byte
  if (exponent > 0) mantissa <- mantissa + 2^52
  shift <- if (exponent == 0) -1074 else exponent - 1023 - 52
  magnitude <- .oba_vp_int_multiply(.oba_vp_int_small(mantissa), 1000000)
  tick <- .oba_vp_int_shift(magnitude, shift)
  tick$sign <- tick$sign * if (negative) -1 else 1
  before <- .oba_vp_int_seconds(.oba_vp_int_add(tick, .oba_vp_int_small(-1)))
  after <- .oba_vp_int_seconds(.oba_vp_int_add(tick, .oba_vp_int_small(1)))
  if (.oba_vp_int_seconds(tick) != value || before == value || after == value) {
    .oba_vp_error("invalid_timestamp", path)
  }
  tick
}

.oba_vp_clock_calendar <- function(value, path) {
  pattern <- paste0(
    "^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):",
    "([0-9]{2}):([0-9]{2})([.,]([0-9]+))?(Z|\\+00:00)\\z"
  )
  matched <- regmatches(value, regexec(pattern, value, perl = TRUE))[[1L]]
  if (!length(matched)) .oba_vp_error("invalid_timestamp", path)
  fields <- as.integer(matched[2:7])
  year <- fields[1L]
  month <- fields[2L]
  day <- fields[3L]
  leap <- year %% 4 == 0 && (year %% 100 != 0 || year %% 400 == 0)
  months <- c(31, if (leap) 29 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
  if (year < 1 || month < 1 || month > 12 || day < 1 ||
        day > months[month] || fields[4L] > 23 || fields[5L] > 59 || fields[6L] > 59) {
    .oba_vp_error("invalid_timestamp", path)
  }
  fraction <- matched[9L]
  if (nchar(fraction) > 6 && grepl("[1-9]", substring(fraction, 7L))) {
    .oba_vp_error("invalid_timestamp", path)
  }
  fraction <- as.double(substr(paste0(fraction, "000000"), 1L, 6L))
  previous <- year - 1
  days <- 365 * previous + floor(previous / 4) - floor(previous / 100) +
    floor(previous / 400) + sum(head(months, month - 1L)) + day - 1 - 719162
  seconds <- days * 86400 + fields[4L] * 3600 + fields[5L] * 60 + fields[6L]
  .oba_vp_int_add(
    .oba_vp_int_multiply(.oba_vp_int_small(seconds), 1000000),
    .oba_vp_int_small(fraction)
  )
}

.oba_vp_clock_coordinate <- function(value, path, lexical = FALSE) {
  if (lexical && .oba_vp_wire_string(value)) .oba_vp_error("invalid_timestamp", path)
  if (.oba_vp_string(value)) {
    return(.oba_vp_clock_calendar(value, path))
  }
  .oba_vp_clock_binary(.oba_vp_number(value, lexical), path)
}

.oba_vp_clock <- function(timestamps, lexical = FALSE) {
  ticks <- vector("list", length(timestamps))
  steps <- rep(FALSE, length(timestamps))
  for (i in seq_along(timestamps)) {
    path <- paste0("/frame/timestamps/", i - 1L)
    ticks[[i]] <- .oba_vp_clock_coordinate(timestamps[[i]], path, lexical)
    if (i > 1L) {
      delta <- .oba_vp_int_subtract(ticks[[i]], ticks[[i - 1L]])
      anchor <- .oba_vp_int_subtract(ticks[[i]], ticks[[1L]])
      if (delta$sign <= 0 || .oba_vp_int_divide(anchor, 60000000)$remainder != 0) {
        .oba_vp_error("invalid_timestamp", path)
      }
      steps[i] <- .oba_vp_int_compare(delta, .oba_vp_int_small(60000000)) == 0
    }
  }
  list(ticks = ticks, steps = steps)
}
