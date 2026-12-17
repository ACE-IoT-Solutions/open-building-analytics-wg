.oba_ac_intervals <- function(value, path, check) {
  intervals <- .oba_ac_array(value, check$lexical)
  if (is.null(intervals)) {
    .oba_ac_issue(check, path)
    return(list())
  }
  result <- list()
  seen <- list()
  previous <- -1
  for (i in seq_along(intervals)) {
    here <- .oba_ac_join(path, "/", .oba_ac_digits(i - 1L))
    interval <- intervals[[i]]
    if (!.oba_ac_shape(interval, c("startMinute", "endMinute"), character(), here, check)) next
    start <- .oba_ac_number(.oba_ac_get(interval, "startMinute", check$lexical), check$lexical)
    end <- .oba_ac_number(.oba_ac_get(interval, "endMinute", check$lexical), check$lexical)
    valid_start <- is.finite(start) && start == floor(start) && start >= 0 && start <= 1439
    valid_end <- is.finite(end) && end == floor(end) && end >= 0 && end <= 1440
    if (!valid_start) .oba_ac_issue(check, .oba_ac_join(here, "/startMinute"))
    if (!valid_end) .oba_ac_issue(check, .oba_ac_join(here, "/endMinute"))
    if (!valid_start || !valid_end) next
    pair <- c(start, end)
    if (any(vapply(seen, function(old) all(old == pair), FALSE))) .oba_ac_issue(check, here)
    seen[length(seen) + 1L] <- list(pair)
    if (start == 0 && end == 0) next
    if (start >= end) .oba_ac_issue(check, .oba_ac_join(here, "/endMinute"))
    if (start < previous) .oba_ac_issue(check, .oba_ac_join(here, "/startMinute"))
    previous <- end
    result[length(result) + 1L] <- list(pair)
  }
  result
}

.oba_ac_schedule <- function(value, path, check) {
  if (!.oba_ac_shape(value, c("weekly", "dateExceptions"), character(), path, check)) {
    return(NULL)
  }
  weekly <- .oba_ac_get(value, "weekly", check$lexical)
  keys <- c("1", "2", "3", "4", "5", "6", "7")
  days <- vector("list", 7L)
  if (.oba_ac_shape(weekly, keys, character(), .oba_ac_join(path, "/weekly"), check)) {
    for (i in seq_along(keys)) {
      days[i] <- list(.oba_ac_intervals(
        .oba_ac_get(weekly, keys[i], check$lexical),
        .oba_ac_join(path, "/weekly/", keys[i]), check
      ))
    }
  }
  exceptions <- .oba_ac_get(value, "dateExceptions", check$lexical)
  dates <- list()
  if (!.oba_ac_object(exceptions, check$lexical)) {
    .oba_ac_issue(check, .oba_ac_join(path, "/dateExceptions"))
  } else {
    for (key in .oba_ac_keys(exceptions, check$lexical)) {
      here <- .oba_ac_join(path, "/dateExceptions/", .oba_ac_pointer(key))
      text <- .oba_ac_character(key, TRUE, ascii = TRUE)
      if (is.null(.oba_ac_date_parse(text))) .oba_ac_issue(check, here)
      intervals <- .oba_ac_intervals(.oba_ac_get(exceptions, key, check$lexical), here, check)
      dates[length(dates) + 1L] <- list(list(date = text, intervals = intervals))
    }
  }
  list(weekly = days, exceptions = dates)
}

.oba_ac_occupied <- function(clock, schedule) {
  intervals <- schedule$weekly[[clock$weekday]]
  for (exception in schedule$exceptions) {
    if (identical(exception$date, clock$date)) intervals <- exception$intervals
  }
  any(vapply(intervals, function(interval) {
    clock$minute >= interval[1L] && clock$minute <
      interval[2L]
  }, FALSE))
}
