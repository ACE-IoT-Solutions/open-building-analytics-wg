.oba_ac_utf8_points <- function(raw) {
  bytes <- as.integer(raw)
  out <- integer(length(bytes))
  used <- 0
  i <- 1
  while (i <= length(bytes)) {
    lead <- bytes[i]
    if (lead < 128L) {
      used <- used + 1L
      out[used] <- lead
      i <- i + 1L
      next
    }
    width <- if (lead >= 194L && lead <= 223L) {
      2L
    } else if (lead >= 224L && lead <= 239L) {
      3L
    } else if (lead >= 240L && lead <= 244L) {
      4L
    } else {
      0L
    }
    if (!width || i + width - 1L > length(bytes)) {
      return(NULL)
    }
    rest <- bytes[seq.int(i + 1L, i + width - 1L)]
    if (any(rest < 128L | rest > 191L)) {
      return(NULL)
    }
    point <- lead %% 2^(7L - width)
    for (part in rest) point <- point * 64L + part - 128L
    lower <- c(0L, 128L, 2048L, 65536L)[width]
    if (point < lower || point > 1114111L || (point >= 55296L && point <= 57343L)) {
      return(NULL)
    }
    used <- used + 1L
    out[used] <- point
    i <- i + width
  }
  as.integer(head(out, used))
}

.oba_ac_utf8_bytes <- function(points) {
  widths <- ifelse(points < 128L, 1L, ifelse(points < 2048L, 2L, ifelse(points < 65536L, 3L, 4L)))
  bytes <- integer(sum(widths))
  at <- 1
  for (point in points) {
    if (point < 128L) {
      encoded <- point
    } else if (point < 2048L) {
      encoded <- c(192L + floor(point / 64L), 128L + point %% 64L)
    } else if (point < 65536L) {
      encoded <- c(
        224L + floor(point / 4096L),
        128L + floor(point / 64L) %% 64L, 128L + point %% 64L
      )
    } else {
      encoded <- c(
        240L + floor(point / 262144L), 128L + floor(point / 4096L) %% 64L,
        128L + floor(point / 64L) %% 64L, 128L + point %% 64L
      )
    }
    bytes[seq.int(at, at + length(encoded) - 1L)] <- encoded
    at <- at + length(encoded)
  }
  as.raw(bytes)
}

.oba_ac_ingress <- function(request) {
  if (typeof(request) == "raw" && is.null(attributes(request))) {
    return(request)
  }
  if (identical(attr(request, "class", exact = TRUE), "json")) request <- unclass(request)
  points <- .oba_ac_points(request)
  if (is.null(points)) .oba_ac_error("invalid_shape", "/request")
  .oba_ac_utf8_bytes(points)
}

.oba_ac_hex_digits <- function(value, width) {
  digits <- strsplit("0123456789abcdef", "", fixed = TRUE)[[1L]]
  result <- character(width)
  for (i in rev(seq_len(width))) {
    result[i] <- digits[value %% 16L + 1L]
    value <- floor(value / 16L)
  }
  paste0(result, collapse = "")
}

.oba_ac_quote <- function(value) {
  points <- .oba_ac_points(value, TRUE)
  if (is.null(points)) stop("Invalid owned AIRCx output string")
  chunks <- character(length(points))
  for (i in seq_along(points)) {
    point <- points[i]
    chunks[i] <- if (point == 34L) {
      "\\\""
    } else if (point == 92L) {
      "\\\\"
    } else if (point < 32L) {
      paste0("\\u", .oba_ac_hex_digits(point, 4L))
    } else {
      intToUtf8(point)
    }
  }
  paste0('"', paste0(chunks, collapse = ""), '"')
}

.oba_ac_json_write <- function(value) {
  if (is.null(value)) {
    return("null")
  }
  if (.oba_ac_text(value, TRUE)) {
    return(.oba_ac_quote(value))
  }
  if (.oba_ac_owned(value, "oba_aircx_number", TRUE)) {
    return(unclass(value)[["token",
             exact = TRUE
           ]])
  }
  if (.oba_ac_object(value, TRUE)) {
    keys <- .oba_ac_keys(value, TRUE)
    values <- .oba_ac_values(value, TRUE)
    parts <- character(length(keys))
    for (i in seq_along(keys)) {
      parts[i] <- paste0(
        .oba_ac_quote(keys[[i]]), ":",
        .oba_ac_json_write(values[[i]])
      )
    }
    return(paste0("{", paste0(parts, collapse = ","), "}"))
  }
  array <- .oba_ac_array(value, TRUE)
  if (!is.null(array)) {
    return(paste0("[", paste0(vapply(array, .oba_ac_json_write, ""),
                    collapse = ","
                  ), "]"))
  }
  if (typeof(value) == "logical" && is.null(attributes(value)) && length(value) == 1L &&
        !is.na(value)) {
    return(if (value) "true" else "false")
  }
  number <- .oba_ac_number(value, TRUE)
  if (length(number) == 1L && is.finite(number)) {
    return(.oba_vp_decimal(number))
  }
  stop("Nonfinite or invalid owned AIRCx output value")
}
