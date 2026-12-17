.oba_ac_json_parse <- function(request) {
  points <- .oba_ac_utf8_points(.oba_ac_ingress(request))
  fail <- function() .oba_ac_error("invalid_shape", "/request")
  if (is.null(points)) fail()
  cursor <- new.env(parent = emptyenv())
  cursor$at <- 1
  count <- length(points)
  point <- function() if (cursor$at <= count) points[cursor$at] else -1L
  space <- function() {
    while (point() %in% c(9L, 10L, 13L, 32L)) cursor$at <- cursor$at + 1
  }
  hexadecimal <- function() {
    value <- 0L
    for (i in seq_len(4L)) {
      p <- point()
      digit <- if (p >= 48L && p <= 57L) {
        p - 48L
      } else if (p >= 65L && p <= 70L) {
        p - 55L
      } else if (p >= 97L && p <= 102L) {
        p - 87L
      } else {
        -1L
      }
      if (digit < 0L) fail()
      value <- value * 16L + digit
      cursor$at <- cursor$at + 1
    }
    value
  }
  quoted <- function() {
    if (point() != 34L) fail()
    cursor$at <- cursor$at + 1
    buffer <- integer(32L)
    used <- 0
    while (point() != 34L) {
      p <- point()
      if (p < 32L) fail()
      cursor$at <- cursor$at + 1
      if (p == 92L) {
        escape <- point()
        cursor$at <- cursor$at + 1
        if (escape == 117L) {
          p <- hexadecimal()
          if (p >= 55296L && p <= 56319L) {
            if (point() != 92L) fail()
            cursor$at <- cursor$at + 1
            if (point() != 117L) fail()
            cursor$at <- cursor$at + 1
            low <- hexadecimal()
            if (low < 56320L || low > 57343L) fail()
            p <- 65536L + (p - 55296L) * 1024L + low - 56320L
          } else if (p >= 56320L && p <= 57343L) {
            fail()
          }
        } else {
          index <- match(escape, c(34L, 92L, 47L, 98L, 102L, 110L, 114L, 116L))
          if (is.na(index)) fail()
          p <- c(34L, 92L, 47L, 8L, 12L, 10L, 13L, 9L)[index]
        }
      }
      used <- used + 1L
      if (used > length(buffer)) length(buffer) <- length(buffer) * 2
      buffer[used] <- p
    }
    cursor$at <- cursor$at + 1
    .oba_ac_string(head(buffer, used))
  }
  literal <- function(word, value) {
    expected <- utf8ToInt(word)
    found <- points[cursor$at + seq_along(expected) - 1L]
    if (!identical(found, expected)) fail()
    cursor$at <- cursor$at + length(expected)
    value
  }
  number <- function() {
    start <- cursor$at
    while (point() != -1L && !point() %in% c(9L, 10L, 13L, 32L, 44L, 93L, 125L)) {
      if (point() < 33L || point() > 127L) fail()
      cursor$at <- cursor$at + 1
    }
    if (cursor$at == start) fail()
    token <- rawToChar(as.raw(points[seq.int(start, cursor$at - 1)]))
    if (!grepl("^-?(0|[1-9][0-9]*)(\\.[0-9]+)?([eE][+-]?[0-9]+)?$", token, perl = TRUE)) fail()
    structure(list(token = token), class = "oba_aircx_number")
  }
  value <- function(depth) {
    space()
    p <- point()
    if (p == 34L) {
      return(quoted())
    }
    if (p == 116L) {
      return(literal("true", TRUE))
    }
    if (p == 102L) {
      return(literal("false", FALSE))
    }
    if (p == 110L) {
      return(literal("null", NULL))
    }
    if (!p %in% c(91L, 123L)) {
      return(number())
    }
    if (depth >= 127L) fail()
    object <- p == 123L
    close <- if (object) 125L else 93L
    cursor$at <- cursor$at + 1
    keys <- vector("list", 4L)
    values <- vector("list", 4L)
    used <- 0
    space()
    if (point() == close) {
      cursor$at <- cursor$at + 1
      return(if (object) .oba_ac_map() else structure(list(), class = "oba_aircx_array"))
    }
    repeat {
      space()
      key <- if (object) quoted() else NULL
      if (object) {
        space()
        if (point() != 58L) fail()
        cursor$at <- cursor$at + 1
      }
      child <- value(depth + 1L)
      index <- used + 1L
      if (object) {
        for (i in seq_len(used)) if (.oba_ac_equal(keys[[i]], key)) index <- i
      }
      if (index > used) {
        used <- index
        if (used > length(values)) {
          length(values) <- length(values) * 2
          length(keys) <- length(values)
        }
        if (object) keys[index] <- list(key)
      }
      values[index] <- list(child)
      space()
      if (point() == close) break
      if (point() != 44L) fail()
      cursor$at <- cursor$at + 1
    }
    cursor$at <- cursor$at + 1
    if (object) {
      .oba_ac_map(head(keys, used), head(values, used))
    } else {
      structure(head(values, used), class = "oba_aircx_array")
    }
  }
  result <- value(0L)
  space()
  if (cursor$at <= count) fail()
  result
}
