.oba_ac_offset_label <- function(offset) {
  magnitude <- abs(offset)
  text <- paste0(
    if (offset < 0) "-" else "+", .oba_ac_digits(floor(magnitude / 3600), 2L), ":",
    .oba_ac_digits(floor(magnitude / 60) %% 60, 2L)
  )
  if (magnitude %% 60 != 0) text <- paste0(text, ":", .oba_ac_digits(magnitude %% 60, 2L))
  text
}

.oba_ac_midnight <- function(parts, zone, path) {
  local <- (.oba_ac_ordinal(parts$year, parts$month, parts$day) - 719162) * 86400
  offsets <- zone$offsets
  if (!is.null(zone$rule)) {
    offsets <- c(offsets, zone$rule$standard, zone$rule$daylight)
  }
  candidates <- numeric()
  for (offset in unique(offsets)) {
    instant <- local - offset
    if (instant < -62135596800 || instant > 253402300799) next
    if (.oba_ac_zone_offset(zone, instant) == offset) candidates <- c(candidates, instant)
  }
  candidates <- unique(candidates)
  if (length(candidates) != 1L) .oba_ac_error("unsupported_clock", path)
  .oba_ac_tick_bounds(.oba_ac_i_mul(.oba_ac_i(candidates[1L]), 1000000), path)
}

.oba_ac_local <- function(tick, zone, daily, path) {
  split <- .oba_ac_seconds_parts(tick)
  offset <- .oba_ac_zone_offset(zone, split$seconds)
  seconds <- split$seconds + offset
  days <- floor(seconds / 86400)
  date <- .oba_ac_date_parts(days)
  if (date$year < 1 || date$year > 9999) .oba_ac_error("unsupported_clock", path)
  minutes <- floor((seconds - days * 86400) / 60)
  midnight <- end <- NULL
  if (daily) {
    following <- .oba_ac_date_parts(days + 1)
    if (following$year > 9999) .oba_ac_error("unsupported_clock", path)
    midnight <- .oba_ac_midnight(date, zone, path)
    end <- .oba_ac_midnight(following, zone, path)
  }
  within_hour <- (minutes %% 60) * 60 + seconds %% 60
  hour <- .oba_ac_i_sub(tick, .oba_ac_i_add(
    .oba_ac_i_mul(.oba_ac_i(within_hour), 1000000),
    .oba_ac_i(split$micros)
  ))
  label <- .oba_ac_date_label(date)
  list(
    tick = tick, tickText = .oba_ac_i_decimal(tick), date = label, midnight = midnight,
    end = end, minute = minutes, weekday = .oba_ac_weekday(days), hour = hour,
    hourLabel = paste0(
      label, "T", .oba_ac_digits(floor(minutes / 60), 2L), ":00:00",
      .oba_ac_offset_label(offset)
    )
  )
}

.oba_ac_row_clock <- function(row, lexical, zone, daily, path) {
  tick <- if (.oba_ac_has(row, "epochMicroseconds", lexical)) {
    .oba_ac_tick_text(.oba_ac_get(row, "epochMicroseconds", lexical), lexical, path)
  } else {
    .oba_ac_utc_tick(.oba_ac_get(row, "timestampUtc", lexical), lexical, path)
  }
  .oba_ac_local(tick, zone, daily, path)
}

.oba_ac_span <- function(first, last) .oba_ac_i_sub(last$tick, first$tick)

.oba_ac_bounds <- function(rows) {
  if (!length(rows)) {
    return(NULL)
  }
  first <- rows[[1L]]$clock
  last <- rows[[length(rows)]]$clock
  list(
    firstSampleMicros = first$tickText, lastSampleMicros = last$tickText,
    sampleCount = length(rows), spanMicroseconds = .oba_ac_i_decimal(.oba_ac_span(first, last))
  )
}
