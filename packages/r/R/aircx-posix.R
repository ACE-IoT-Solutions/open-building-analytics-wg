.oba_ac_posix <- function(text) {
  points <- utf8ToInt(text)
  cursor <- new.env(parent = emptyenv())
  cursor$at <- 1L
  peek <- function() if (cursor$at <= length(points)) points[cursor$at] else -1L
  fail <- function() stop("Invalid owned AIRCx POSIX footer")
  name <- function() {
    count <- 0L
    if (peek() == 60L) {
      cursor$at <- cursor$at + 1L
      while (peek() != 62L) {
        if (!peek() %in% c(43L, 45L, 48:57, 65:90, 97:122)) fail()
        count <- count + 1L
        cursor$at <- cursor$at + 1L
      }
      cursor$at <- cursor$at + 1L
    } else {
      while (peek() %in% c(65:90, 97:122)) {
        count <- count + 1L
        cursor$at <- cursor$at + 1L
      }
    }
    if (count < 3L) fail()
  }
  number <- function() {
    value <- 0
    start <- cursor$at
    while (peek() >= 48L && peek() <= 57L) {
      value <- value * 10 + peek() - 48L
      cursor$at <- cursor$at + 1L
    }
    if (cursor$at == start) fail()
    value
  }
  time <- function() {
    sign <- 1
    if (peek() %in% c(43L, 45L)) {
      if (peek() == 45L) sign <- -1
      cursor$at <- cursor$at + 1L
    }
    hour <- number()
    minute <- second <- 0
    if (peek() == 58L) {
      cursor$at <- cursor$at + 1L
      minute <- number()
      if (peek() == 58L) {
        cursor$at <- cursor$at + 1L
        second <- number()
      }
    }
    if (hour > 167 || minute > 59 || second > 59) fail()
    sign * (hour * 3600 + minute * 60 + second)
  }
  rule <- function() {
    kind <- if (peek() == 77L) "month" else if (peek() == 74L) "julian" else "ordinal"
    if (kind != "ordinal") cursor$at <- cursor$at + 1L
    first <- number()
    week <- weekday <- NULL
    if (kind == "month") {
      if (peek() != 46L) fail()
      cursor$at <- cursor$at + 1L
      week <- number()
      if (peek() != 46L) fail()
      cursor$at <- cursor$at + 1L
      weekday <- number()
      if (first < 1 || first > 12 || week < 1 || week > 5 || weekday > 6) fail()
    } else if ((kind == "julian" && (first < 1 || first > 365)) || first > 365) {
      fail()
    }
    seconds <- 7200
    if (peek() == 47L) {
      cursor$at <- cursor$at + 1L
      seconds <- time()
    }
    list(kind = kind, first = first, week = week, weekday = weekday, seconds = seconds)
  }
  name()
  standard <- -time()
  if (peek() == -1L) {
    return(list(standard = standard, daylight = NULL))
  }
  name()
  daylight <- if (peek() == 44L) standard + 3600 else -time()
  if (peek() != 44L) fail()
  cursor$at <- cursor$at + 1L
  start <- rule()
  if (peek() != 44L) fail()
  cursor$at <- cursor$at + 1L
  end <- rule()
  if (peek() != -1L) fail()
  list(standard = standard, daylight = daylight, start = start, end = end)
}

.oba_ac_rule_seconds <- function(rule, year) {
  if (rule$kind == "month") {
    weekday <- (.oba_ac_ordinal(year, rule$first, 1) - 719162 + 4) %% 7
    day <- 1 + (rule$weekday - weekday) %% 7 + 7 * (rule$week - 1)
    if (day > .oba_ac_month_days(year, rule$first)) day <- day - 7
    ordinal <- .oba_ac_ordinal(year, rule$first, day)
  } else {
    day <- rule$first - if (rule$kind == "julian") 1 else 0
    if (rule$kind == "julian" && .oba_ac_leap(year) && rule$first >= 60) day <- day + 1
    ordinal <- .oba_ac_ordinal(year, 1, 1) + day
  }
  (ordinal - 719162) * 86400 + rule$seconds
}

.oba_ac_posix_offset <- function(rule, seconds) {
  if (is.null(rule$daylight)) {
    return(rule$standard)
  }
  year <- .oba_ac_date_parts(floor(seconds / 86400))$year
  events <- list()
  for (current in seq.int(year - 1, year + 1)) {
    events[[length(events) + 1L]] <- list(
      time = .oba_ac_rule_seconds(
        rule$end,
        current
      ) - rule$daylight,
      offset = rule$standard, rank = 0
    )
    events[[length(events) + 1L]] <- list(
      time = .oba_ac_rule_seconds(
        rule$start,
        current
      ) - rule$standard,
      offset = rule$daylight, rank = 1
    )
  }
  order <- order(vapply(events, `[[`, 0, "time"), vapply(events, `[[`, 0, "rank"), method = "radix")
  offset <- rule$standard
  for (index in order) if (events[[index]]$time <= seconds) offset <- events[[index]]$offset
  offset
}
