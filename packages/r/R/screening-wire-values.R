# lexical=TRUE is confined to graphs made by our JSON/CSV readers.
.oba_s6_wire_error <- function(code, message, path = "", sqlstate = NULL) {
  stop(structure(list(
    message = message, call = NULL, code = code, path = path,
    sourceSqlState = sqlstate,
    classification = if (identical(sqlstate, "22003")) "source_arithmetic_overflow" else NULL
  ), class = c("oba_screening_error", "error", "condition")))
}

.oba_s6_wire_pointer <- function(prefix, key) {
  .oba_ac_join(prefix, "/", .oba_ac_pointer(key))
}

.oba_s6_wire_keys <- function(value) .oba_ac_keys(value, TRUE)
.oba_s6_wire_get <- function(value, key) .oba_ac_get(value, key, TRUE)
.oba_s6_wire_has <- function(value, key) .oba_ac_has(value, key, TRUE)

.oba_s6_wire_shape <- function(value, required, optional = character()) {
  if (!.oba_ac_object(value, TRUE)) {
    return(FALSE)
  }
  keys <- .oba_s6_wire_keys(value)
  allowed <- c(required, optional)
  all(vapply(required, function(key) .oba_s6_wire_has(value, key), FALSE)) &&
    all(vapply(keys, function(key) {
      any(vapply(allowed, function(name) .oba_ac_equal(key, name), FALSE))
    }, FALSE))
}

.oba_s6_wire_nonblank <- function(value) {
  points <- .oba_ac_points(value, TRUE)
  whitespace <- c(9:13, 28:32, 133, 160, 5760, 8192:8202, 8232, 8233, 8239, 8287, 12288)
  !is.null(points) && any(!points %in% whitespace)
}

.oba_s6_wire_parse <- function(value, path) {
  tryCatch(.oba_ac_json_parse(value), oba_aircx_error = function(e) {
    .oba_s6_wire_error("invalid_input", "Expected complete scalar-Unicode UTF8 JSON", path)
  })
}

.oba_s6_wire_cell <- function(value) {
  # CP strings are integer-backed; never pass them to the typed numeric-cell helper.
  if (!.oba_ac_owned(value, "oba_aircx_number", TRUE)) {
    return(NA_real_)
  }
  number <- .oba_ac_number(value, TRUE)
  if (is.finite(number)) number else NA_real_
}
