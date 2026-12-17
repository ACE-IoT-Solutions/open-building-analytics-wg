# Owned lexical strings exist only when R cannot materialize an exact NUL string.
.oba_vp_wire_string <- function(value) inherits(value, "oba_vp_wire_string")

.oba_vp_text_points <- function(value) {
  if (.oba_vp_wire_string(value)) {
    return(unclass(value)[["points", exact = TRUE]])
  }
  utf8ToInt(value)
}

.oba_vp_text <- function(points) {
  points <- as.integer(points)
  if (any(points == 0L)) {
    return(structure(list(points = points), class = "oba_vp_wire_string"))
  }
  intToUtf8(points)
}

.oba_vp_text_equal <- function(left, right) {
  if (!.oba_vp_wire_string(left) && !.oba_vp_wire_string(right)) {
    return(isTRUE(left == right))
  }
  identical(.oba_vp_text_points(left), .oba_vp_text_points(right))
}

.oba_vp_identity_equal <- function(left, right) {
  if (!.oba_vp_wire_string(left) && !.oba_vp_wire_string(right)) {
    return(identical(left, right))
  }
  .oba_vp_text_equal(left, right)
}

.oba_vp_text_in <- function(value, choices) {
  any(vapply(choices, function(choice) .oba_vp_text_equal(value, choice), FALSE))
}

.oba_vp_hex <- function(value, width) {
  digits <- "0123456789abcdef"
  output <- rep("0", width)
  for (i in rev(seq_len(width))) {
    digit <- value %% 16
    output[i] <- substr(digits, digit + 1L, digit + 1L)
    value <- floor(value / 16)
  }
  paste0(output, collapse = "")
}

.oba_vp_text_order_key <- function(value) {
  points <- .oba_vp_text_points(value)
  paste0(vapply(points, .oba_vp_hex, "", width = 6L), collapse = "")
}

.oba_vp_text_json <- function(value) {
  points <- .oba_vp_text_points(value)
  pieces <- vapply(points, function(point) {
    if (point == 34L) {
      return(intToUtf8(c(92L, 34L)))
    }
    if (point == 92L) {
      return(intToUtf8(c(92L, 92L)))
    }
    if (point < 32L) {
      return(paste0(intToUtf8(c(92L, 117L)), .oba_vp_hex(point, 4L)))
    }
    intToUtf8(point)
  }, "")
  paste0('"', paste0(pieces, collapse = ""), '"')
}

.oba_vp_transport_bytes <- function(value) {
  if (typeof(value) == "raw" && !is.object(value) && is.null(attr(value, "dim", exact = TRUE))) {
    return(value)
  }
  if (!is.character(value) || isS4(value)) .oba_vp_error("invalid_configuration", "")
  tag <- attr(value, "class", exact = TRUE)
  if (!is.null(tag) && !identical(tag, "json")) .oba_vp_error("invalid_configuration", "")
  # Unclass before length/other inspection: never dispatch a caller's methods.
  if (!is.null(tag)) value <- unclass(value)
  if (length(value) != 1L || is.na(value) || !is.null(attr(value, "dim", exact = TRUE))) {
    .oba_vp_error("invalid_configuration", "")
  }
  if (Encoding(value) %in% c("latin1", "bytes")) .oba_vp_error("invalid_configuration", "")
  charToRaw(value)
}
