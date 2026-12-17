# Read one Unicode scalar from strict UTF-8 bytes; callers own JSON syntax errors.
.oba_vp_utf8_scalar <- function(bytes, start, fail) {
  first <- bytes[start]
  count <- if (first < 128L) {
    1L
  } else if (first >= 194L && first <= 223L) {
    2L
  } else if (first >= 224L && first <= 239L) {
    3L
  } else if (first >= 240L && first <= 244L) {
    4L
  } else {
    0L
  }
  if (!count || start + count - 1L > length(bytes)) fail()
  if (count == 1L) {
    return(list(point = first, count = count))
  }
  continuation <- bytes[seq.int(start + 1L, start + count - 1L)]
  if (any(continuation < 128L | continuation > 191L)) fail()
  point <- first %% 2^(7L - count)
  for (byte in continuation) point <- point * 64L + byte - 128L
  lower <- c(0L, 128L, 2048L, 65536L)[count]
  if (point < lower || point > 1114111L || (point >= 55296L && point <= 57343L)) fail()
  list(point = point, count = count)
}

.oba_vp_json_bytes <- function(raw) {
  if (typeof(raw) != "raw" || is.object(raw) || !is.null(attr(raw, "dim", exact = TRUE))) {
    .oba_vp_error("invalid_configuration", "")
  }
  bytes <- as.integer(raw)
  size <- length(bytes)
  cursor <- new.env(parent = emptyenv())
  cursor$position <- 1L
  fail <- function() .oba_vp_error("invalid_configuration", "")
  at <- function() if (cursor$position <= size) bytes[cursor$position] else -1L
  space <- function() {
    while (at() %in% c(9L, 10L, 13L, 32L)) cursor$position <- cursor$position + 1L
  }
  hex4 <- function() {
    if (cursor$position + 3L > size) fail()
    value <- 0L
    for (i in 1:4) {
      byte <- at()
      digit <- if (byte >= 48L && byte <= 57L) {
        byte - 48L
      } else if (byte >= 65L && byte <= 70L) {
        byte - 55L
      } else if (byte >= 97L && byte <= 102L) {
        byte - 87L
      } else {
        -1L
      }
      if (digit < 0L) fail()
      value <- value * 16L + digit
      cursor$position <- cursor$position + 1L
    }
    value
  }
  string <- function() {
    cursor$position <- cursor$position + 1L
    points <- integer()
    while (cursor$position <= size) {
      byte <- at()
      cursor$position <- cursor$position + 1L
      if (byte == 34L) {
        return(.oba_vp_text(points))
      }
      if (byte < 32L) fail()
      if (byte == 92L) {
        escaped <- at()
        cursor$position <- cursor$position + 1L
        if (escaped == 117L) {
          point <- hex4()
          if (point >= 55296L && point <= 56319L) {
            if (at() != 92L) fail()
            cursor$position <- cursor$position + 1L
            if (at() != 117L) fail()
            cursor$position <- cursor$position + 1L
            low <- hex4()
            if (low < 56320L || low > 57343L) fail()
            point <- 65536L + (point - 55296L) * 1024L + low - 56320L
          } else if (point >= 56320L && point <= 57343L) {
            fail()
          }
        } else {
          index <- match(escaped, c(34L, 92L, 47L, 98L, 102L, 110L, 114L, 116L))
          if (is.na(index)) fail()
          point <- c(34L, 92L, 47L, 8L, 12L, 10L, 13L, 9L)[index]
        }
      } else if (byte >= 128L) {
        decoded <- .oba_vp_utf8_scalar(bytes, cursor$position - 1L, fail)
        point <- decoded$point
        cursor$position <- cursor$position + decoded$count - 1L
      } else {
        point <- byte
      }
      points <- c(points, point)
    }
    fail()
  }
  value <- function(depth = 0L) {
    space()
    byte <- at()
    if (byte == 34L) {
      return(string())
    }
    if (byte %in% c(123L, 91L)) {
      if (depth >= 127L) fail()
      object <- byte == 123L
      close <- if (object) 125L else 93L
      cursor$position <- cursor$position + 1L
      keys <- items <- list()
      space()
      if (at() != close) {
        repeat {
          key <- NULL
          if (object) {
            if (at() != 34L) fail()
            key <- string()
            space()
            if (at() != 58L) fail()
            cursor$position <- cursor$position + 1L
          }
          item <- value(depth + 1L) # every lexical string is checked before duplicate replacement
          index <- NA_integer_
          if (object) {
            for (i in seq_along(keys)) {
              if (.oba_vp_text_equal(keys[[i]], key)) {
                index <- i
                break
              }
            }
          }
          if (is.na(index)) {
            items[length(items) + 1L] <- list(item)
            if (object) keys[[length(keys) + 1L]] <- key
          } else {
            items[index] <- list(item)
          }
          space()
          if (at() == close) break
          if (at() != 44L) fail()
          cursor$position <- cursor$position + 1L
          space()
        }
      }
      cursor$position <- cursor$position + 1L
      if (object) .oba_vp_map(keys, items) else structure(items, class = "oba_vp_json_array")
    } else {
      start <- cursor$position
      while (at() >= 0L && !at() %in% c(9L, 10L, 13L, 32L, 44L, 93L, 125L)) {
        if (at() < 32L || at() > 127L) fail()
        cursor$position <- cursor$position + 1L
      }
      if (cursor$position == start) fail()
      token <- rawToChar(as.raw(bytes[seq.int(start, cursor$position - 1L)]))
      if (token == "null") {
        return(NULL)
      }
      if (token == "true") {
        return(TRUE)
      }
      if (token == "false") {
        return(FALSE)
      }
      if (!grepl("^-?(0|[1-9][0-9]*)(\\.[0-9]+)?([eE][+-]?[0-9]+)?\\z", token, perl = TRUE)) fail()
      structure(token, class = "oba_vp_number_token")
    }
  }
  result <- value()
  space()
  if (cursor$position <= size) fail()
  result
}
