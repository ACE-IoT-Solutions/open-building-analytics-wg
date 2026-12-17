.oba_ac_leap <- function(year) year %% 4 == 0 && (year %% 100 != 0 || year %% 400 == 0)

.oba_ac_month_days <- function(year, month) {
  c(31, if (.oba_ac_leap(year)) 29 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[month]
}

.oba_ac_ordinal <- function(year, month, day) {
  previous <- year - 1
  before <- c(0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)[month]
  365 * previous + floor(previous / 4) - floor(previous / 100) + floor(previous / 400) +
    before + as.integer(month > 2 && .oba_ac_leap(year)) + day - 1
}

.oba_ac_date_parts <- function(days) {
  ordinal <- days + 719162
  low <- -1
  high <- 10002
  while (low < high) {
    middle <- floor((low + high) / 2)
    if (.oba_ac_ordinal(middle, 1, 1) <= ordinal) low <- middle + 1 else high <- middle
  }
  year <- low - 1
  remainder <- ordinal - .oba_ac_ordinal(year, 1, 1)
  month <- 1
  while (remainder >= .oba_ac_month_days(year, month)) {
    remainder <- remainder - .oba_ac_month_days(year, month)
    month <- month + 1
  }
  list(year = year, month = month, day = remainder + 1)
}

.oba_ac_date_label <- function(parts) {
  paste0(
    .oba_ac_digits(parts$year, 4L), "-", .oba_ac_digits(parts$month, 2L), "-",
    .oba_ac_digits(parts$day, 2L)
  )
}

.oba_ac_date_parse <- function(text) {
  if (is.null(text) || !grepl("\\A[0-9]{4}-[0-9]{2}-[0-9]{2}\\z", text, perl = TRUE)) {
    return(NULL)
  }
  number <- function(a, b) {
    value <- 0
    for (digit in as.integer(charToRaw(substr(text, a, b))) - 48L) value <- value * 10 + digit
    value
  }
  year <- number(1L, 4L)
  month <- number(6L, 7L)
  day <- number(9L, 10L)
  if (year < 1 || year > 9999 || month < 1 || month > 12 ||
        day < 1 || day > .oba_ac_month_days(year, month)) {
    return(NULL)
  }
  list(year = year, month = month, day = day)
}

.oba_ac_ascii_number <- function(text) {
  value <- 0
  for (digit in as.integer(charToRaw(text)) - 48L) value <- value * 10 + digit
  value
}

.oba_ac_utc_tick <- function(value, lexical, path) {
  text <- .oba_ac_character(value, lexical, ascii = TRUE)
  pattern <- paste0(
    "\\A([0-9]{4}-[0-9]{2}-[0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})",
    "(?:\\.([0-9]+))?(Z|\\+00:00)\\z"
  )
  match <- if (is.null(text)) {
    character()
  } else {
    regmatches(text, regexec(pattern, text,
      perl = TRUE
    ))[[1L]]
  }
  if (!length(match)) .oba_ac_error("invalid_timestamp", path)
  date <- .oba_ac_date_parse(match[2L])
  hour <- .oba_ac_ascii_number(match[3L])
  minute <- .oba_ac_ascii_number(match[4L])
  second <- .oba_ac_ascii_number(match[5L])
  fraction <- match[6L]
  extra <- if (nchar(fraction, type = "bytes") > 6L) substring(fraction, 7L) else ""
  if (is.null(date) || hour > 23 || minute > 59 || second > 59 || grepl("[1-9]", extra)) {
    .oba_ac_error("invalid_timestamp", path)
  }
  padded <- paste0(substr(fraction, 1L, 6L), "000000")
  micros <- .oba_ac_ascii_number(substr(padded, 1L, 6L))
  days <- .oba_ac_ordinal(date$year, date$month, date$day) - 719162
  seconds <- days * 86400 + hour * 3600 + minute * 60 + second
  tick <- .oba_ac_i_add(.oba_ac_i_mul(.oba_ac_i(seconds), 1000000), .oba_ac_i(micros))
  .oba_ac_tick_bounds(tick, path)
}

.oba_ac_weekday <- function(days) ((days + 3) %% 7) + 1
