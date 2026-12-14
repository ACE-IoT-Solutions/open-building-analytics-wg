.oba_source_clock_parse <- function(text) {
  pattern <- paste0(
    "^([0-9]{4})-([0-9]{2})-([0-9]{2})T",
    "([0-9]{2}):([0-9]{2}):([0-9]{2})([.][0-9]+)?(Z|[+]00:00)$"
  )
  if (
    !is.character(text) || length(text) != 1 || is.na(text) || !grepl(pattern, text) ||
      grepl("[^0-9TZ+:.-]", text)
  ) {
    .oba_source_error("invalid_timestamp", "Expected complete explicit UTC ISO text")
  }
  fields <- regmatches(text, regexec(pattern, text))[[1]]
  y <- as.double(fields[2])
  m <- as.double(fields[3])
  day <- as.double(fields[4])
  h <- as.double(fields[5])
  minute <- as.double(fields[6])
  second <- as.double(fields[7])
  leap <- y %% 4 == 0 && (y %% 100 != 0 || y %% 400 == 0)
  months <- c(31, if (leap) 29 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
  if (
    y < 1 || m < 1 || m > 12 || day < 1 || day > months[m] || h > 23 || minute > 59 ||
      second > 59
  ) {
    .oba_source_error("invalid_timestamp", "Invalid UTC calendar")
  }
  fraction <- substring(fields[8], 2)
  if (nchar(fraction) > 6 && grepl("[1-9]", substring(fraction, 7))) {
    .oba_source_error("timestamp_precision", "Cannot truncate nonzero submicrosecond evidence")
  }
  fraction <- substr(paste0(fraction, "000000"), 1, 6)
  before <- function(year) {
    floor((year - 1) / 4) - floor((year - 1) / 100) + floor(
      (
        year -
          1
      ) / 400
    )
  }
  days <- 365 * (y - 1970) + before(y) - before(1970) + sum(utils::head(months, m - 1)) + day -
    1
  seconds <- days * 86400 + h * 3600 + minute * 60 + second
  .oba_source_big_add(
    .oba_source_big_pow10(.oba_source_big_small(seconds), 6),
    .oba_source_big(fraction)
  )
}

.oba_source_clock_float <- function(value) {
  exact <- .oba_source_float_exact(value)
  numerator <- .oba_source_big_pow10(exact$c, 6)
  denominator <- .oba_source_big_pow10(.oba_source_big("1"), exact$scale)
  tick <- .oba_source_big_round(numerator, denominator, even = TRUE)
  decoded <- as.double(.oba_source_num_text(.oba_source_num(tick, 6)))
  if (decoded != value) {
    .oba_source_error("timestamp_precision", "Coordinate does not reconstruct an exact tick")
  }
  for (step in c(-1, 1)) {
    adjacent <- .oba_source_big_add(tick, .oba_source_big_small(step))
    if (as.double(.oba_source_num_text(.oba_source_num(adjacent, 6))) == value) {
      .oba_source_error(
        "ambiguous_timestamp",
        "Adjacent microsecond ticks share this coordinate"
      )
    }
  }
  tick
}

.oba_source_clock <- function(value) {
  if (is.character(value)) {
    return(.oba_source_clock_parse(value))
  }
  if (inherits(value, "POSIXct")) {
    zone <- attr(value, "tzone")
    if (is.null(zone) || !length(zone) || !zone[1] %in% c("UTC", "GMT", "Etc/UTC")) {
      .oba_source_error("invalid_timestamp", "POSIXct source clock must explicitly be UTC")
    }
    value <- as.double(value)
  }
  .oba_source_clock_float(.oba_source_finite(value))
}

.oba_source_intervals <- function(ticks) {
  holds <- numeric(length(ticks))
  gaps <- logical(length(ticks))
  if (length(ticks) > 1) {
    maximum <- .oba_source_big("3600000000")
    for (i in 2:length(ticks)) {
      duration <- .oba_source_big_sub(ticks[[i]], ticks[[i - 1]])
      if (duration$s <= 0) {
        .oba_source_error(
          "invalid_timestamp",
          "Clock must strictly increase",
          paste0("/rows/", i - 1)

        )
      }
      if (.oba_source_big_cmp(duration, maximum) > 0) {
        gaps[i - 1] <- TRUE
      } else {
        holds[i - 1] <- as.double(.oba_source_big_text(duration))
      }
    }
  }
  list(holds = holds, gaps = gaps)
}

.oba_source_hour <- function(tick) {
  division <- .oba_source_big_divmod(tick, .oba_source_big("3600000000"))
  if (tick$s < 0 && division$r$s != 0) {
    division$q <- .oba_source_big_sub(division$q, .oba_source_big("1"))
  }
  .oba_source_big_text(division$q)
}
