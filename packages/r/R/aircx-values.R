.oba_ac_profile <- function() "oba-aircx-pnnl27338-corrected-v1"

.oba_ac_ids <- function() {
  c(paste0("aircx.air.", c(
    "low-sat", "high-sat", "no-sat-target-reset", "unoccupied-fan-operation",
    "low-duct-pressure", "high-duct-pressure", "no-pressure-target-reset"
  )), paste0("aircx.econ.", c(
    "temperature-sensor-inconsistency", "insufficient-economizing",
    "unnecessary-economizing", "excess-outdoor-intake", "insufficient-outdoor-intake"
  )), paste0("aircx.hw.", c(
    "high-loop-pressure", "no-loop-pressure-target-reset", "high-supply-water-temperature",
    "no-supply-water-target-reset", "low-water-delta-t"
  )))
}

.oba_ac_owned <- function(value, kind, lexical) {
  lexical && identical(attr(value, "class", exact = TRUE), kind)
}

.oba_ac_string <- function(points) structure(as.integer(points), class = "oba_aircx_string")

.oba_ac_points <- function(value, lexical = FALSE) {
  if (.oba_ac_owned(value, "oba_aircx_string", lexical)) {
    return(unclass(value))
  }
  if (typeof(value) != "character" || !is.null(attr(value, "class")) ||
        length(value) != 1L || is.na(value)) {
    return(NULL)
  }
  encoding <- Encoding(value)
  if (encoding == "bytes") {
    return(NULL)
  }
  bytes <- charToRaw(value)
  # An explicit Latin-1 mark has a known scalar mapping; no locale guess/transcode.
  if (encoding == "latin1") {
    return(as.integer(bytes))
  }
  .oba_ac_utf8_points(bytes)
}

.oba_ac_text <- function(value, lexical = FALSE, nonempty = FALSE) {
  points <- .oba_ac_points(value, lexical)
  !is.null(points) && (!nonempty || length(points) > 0L)
}

.oba_ac_equal <- function(left, right, lexical = TRUE) {
  a <- .oba_ac_points(left, lexical)
  b <- .oba_ac_points(right, lexical)
  !is.null(a) && !is.null(b) && identical(a, b)
}

.oba_ac_string_compare <- function(a, b) {
  a <- .oba_ac_points(a, TRUE)
  b <- .oba_ac_points(b, TRUE)
  for (i in seq_len(min(length(a), length(b)))) {
    if (a[i] != b[i]) {
      return(sign(a[i] - b[i]))
    }
  }
  sign(length(a) - length(b))
}

.oba_ac_join <- function(...) {
  pieces <- lapply(list(...), .oba_ac_points, lexical = TRUE)
  .oba_ac_string(as.integer(unlist(pieces, use.names = FALSE)))
}

.oba_ac_pointer <- function(value) {
  out <- integer()
  for (point in .oba_ac_points(value, TRUE)) {
    out <- c(out, if (point == 126L) c(126L, 48L) else if (point == 47L) c(126L, 49L) else point)
  }
  .oba_ac_string(out)
}

.oba_ac_character <- function(value, lexical = TRUE, ascii = FALSE) {
  points <- .oba_ac_points(value, lexical)
  if (is.null(points) || any(points == 0L) || (ascii && any(points > 127L))) {
    return(NULL)
  }
  intToUtf8(points)
}

.oba_ac_error <- function(code, path) {
  classes <- c(
    "oba_aircx_error", if (code == "not_implemented") "oba_not_implemented",
    "error", "condition"
  )
  stop(structure(list(message = code, call = NULL, code = code, path = path), class = classes))
}

.oba_ac_envelope <- function(error) {
  fields <- unclass(error)
  path <- fields[["path", exact = TRUE]]
  text <- .oba_ac_character(path)
  list(error = list(
    code = fields[["code", exact = TRUE]], path =
      if (is.null(text)) path else text
  ))
}

.oba_ac_object <- function(value, lexical = FALSE) {
  if (.oba_ac_owned(value, "oba_aircx_map", lexical)) {
    return(TRUE)
  }
  if (typeof(value) != "list" || !is.null(attr(value, "class"))) {
    return(FALSE)
  }
  keys <- names(value)
  if (is.null(keys) || !is.null(attr(keys, "class")) || anyNA(keys) ||
        anyDuplicated(keys)) {
    return(FALSE)
  }
  all(vapply(seq_along(keys), function(i) !is.null(.oba_ac_points(keys[i])), FALSE))
}

.oba_ac_keys <- function(value, lexical = FALSE) {
  if (.oba_ac_owned(value, "oba_aircx_map", lexical)) {
    return(unclass(value)[["keys", exact = TRUE]])
  }
  lapply(names(value), function(key) .oba_ac_string(.oba_ac_points(key)))
}

.oba_ac_values <- function(value, lexical = FALSE) {
  if (.oba_ac_owned(value, "oba_aircx_map", lexical)) {
    return(unclass(value)[["values",
             exact = TRUE
           ]])
  }
  value
}

.oba_ac_find <- function(value, key, lexical = FALSE) {
  keys <- .oba_ac_keys(value, lexical)
  for (i in seq_along(keys)) if (.oba_ac_equal(keys[[i]], key)) {
    return(i)
  }
  0L
}

.oba_ac_get <- function(value, key, lexical = FALSE) {
  if (!.oba_ac_object(value, lexical)) {
    return(NULL)
  }
  index <- .oba_ac_find(value, key, lexical)
  if (index == 0L) {
    return(NULL)
  }
  .oba_ac_values(value, lexical)[[index]]
}

.oba_ac_has <- function(value, key, lexical = FALSE) {
  .oba_ac_object(value, lexical) && .oba_ac_find(value, key, lexical) != 0L
}

.oba_ac_map <- function(keys = list(), values = list()) {
  structure(list(keys = keys, values = values), class = "oba_aircx_map")
}

.oba_ac_array <- function(value, lexical = FALSE, columns = FALSE) {
  if (.oba_ac_owned(value, "oba_aircx_array", lexical)) {
    return(unclass(value))
  }
  if (!is.null(attributes(value))) {
    return(NULL)
  }
  if (typeof(value) == "list") {
    return(value)
  }
  if (columns && typeof(value) == "character") {
    return(as.list(value))
  }
  NULL
}

.oba_ac_number <- function(value, lexical = FALSE) {
  if (.oba_ac_owned(value, "oba_aircx_number", lexical)) {
    token <- unclass(value)[["token", exact = TRUE]]
    number <- as.double(token)
    if (!is.na(number) && number == 0 && startsWith(token, "-")) number <- -abs(number)
    return(number)
  }
  if (!typeof(value) %in% c("integer", "double") || !is.null(attributes(value)) ||
        length(value) != 1L) {
    return(NA_real_)
  }
  as.double(value)
}

.oba_ac_scalar <- function(value, lexical = FALSE) {
  if (is.null(value)) {
    return(TRUE)
  }
  if (.oba_ac_owned(value, "oba_aircx_string", lexical) ||
        .oba_ac_owned(value, "oba_aircx_number", lexical)) {
    return(TRUE)
  }
  is.null(attributes(value)) && length(value) == 1L &&
    typeof(value) %in% c("integer", "double", "logical", "character")
}

.oba_ac_empty_object <- function() structure(list(), names = character())
