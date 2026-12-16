.oba_apar_clock_text <- function(value, path) {
  pattern <- paste0(
    "\\A([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):",
    "([0-9]{2}):([0-9]{2})(?:[.]([0-9]{1,9}))?(?:Z|[+]00:00)\\z"
  )
  matches <- regmatches(value, regexec(pattern, value, perl = TRUE))[[1]]
  invalid <- function() {
    .oba_apar_error("invalid_timestamp", path, "expected an exact UTC timestamp")
  }
  if (!length(matches)) invalid()
  parts <- as.integer(matches[2:7])
  year <- parts[1]
  month <- parts[2]
  day <- parts[3]
  hour <- parts[4]
  minute <- parts[5]
  second <- parts[6]
  leap <- year %% 4L == 0L && (year %% 100L != 0L || year %% 400L == 0L)
  month_days <- c(
    31L, if (leap) 29L else 28L, 31L, 30L, 31L, 30L,
    31L, 31L, 30L, 31L, 30L, 31L
  )
  if (year < 1L || month < 1L || month > 12L || day < 1L ||
        day > month_days[month] || hour > 23L || minute > 59L || second > 59L) {
    invalid()
  }
  before <- year - 1
  leap_days <- before %/% 4 - before %/% 100 + before %/% 400
  epoch_before <- 1969
  epoch_leaps <- epoch_before %/% 4 - epoch_before %/% 100 + epoch_before %/% 400
  days <- 365 * (year - 1970) + leap_days - epoch_leaps + day - 1
  if (month > 1L) days <- days + sum(month_days[seq_len(month - 1L)])
  whole <- days * 86400 + hour * 3600 + minute * 60 + second
  fraction <- if (length(matches) >= 8L && nzchar(matches[8])) matches[8] else ""
  nanos <- if (nzchar(fraction)) {
    as.double(paste0(fraction, strrep("0", 9L - nchar(fraction))))
  } else {
    0
  }
  # Truncate the signed whole coordinate toward zero before binary64 projection.
  remainder <- nanos
  if (whole < 0 && nanos > 0) {
    whole <- whole + 1
    remainder <- nanos - 1e9
  }
  number <- whole + remainder / 1e9
  digits <- .oba_apar_digits(paste0(sprintf("%.0f", abs(whole)), sprintf("%09.0f", abs(remainder))))
  list(number = number, kind = "utc", exact = list(
    negative = (whole < 0 || remainder < 0) && digits != "0", digits = digits, scale = 9L
  ))
}

.oba_apar_clock_transport <- function(values) {
  if (!.oba_apar_array(values)) {
    .oba_apar_error(
      "invalid_timestamp", "/rows/0/timestamp",
      "APAR clocks require original UTC text or explicit raw binary64 values; no class coercion"
    )
  }
  result <- numeric(length(values))
  previous <- NULL
  for (i in seq_along(values)) {
    value <- values[[i]]
    path <- paste0("/rows/", i - 1L, "/timestamp")
    if (!is.object(value) && is.character(value) && length(value) == 1L && !is.na(value)) {
      current <- .oba_apar_clock_text(value, path)
    } else {
      number <- .oba_apar_number(value)
      if (is.na(number)) .oba_apar_error("invalid_timestamp", path, "invalid raw clock kind/value")
      current <- list(number = number, kind = "raw", exact = NULL)
    }
    if (!is.null(previous)) {
      if (!identical(current$kind, previous$kind)) {
        .oba_apar_error(
          "invalid_timestamp", path, "clock coordinate families must remain homogeneous"
        )
      }
      both_raw <- identical(previous$kind, "raw") && identical(current$kind, "raw")
      original_order <- if (both_raw) {
        current$number > previous$number
      } else {
        .oba_apar_clock_compare(current$exact, previous$exact) > 0
      }
      original60 <- if (both_raw) {
        current$number - previous$number == 60
      } else {
        .oba_apar_clock_compare(current$exact, .oba_apar_clock_plus60(previous$exact)) == 0
      }
      projected60 <- current$number - previous$number == 60
      if (!original_order || current$number <= previous$number || original60 != projected60) {
        .oba_apar_error(
          "invalid_timestamp", path,
          "clock projection changes ordering or exact60-second adjacency"
        )
      }
    }
    result[i] <- current$number
    previous <- current
  }
  result
}
