.oba_econ_profile <- function() "openfdd-economizer-postgres-16b34032-v1"
.oba_econ_ids <- function() paste0("openfdd.econ-", 1:6)

.oba_econ_error <- function(code, message, path = "", sqlstate = NULL) {
  stop(structure(list(
    message = message, call = NULL, code = code, path = path, sqlstate = sqlstate
  ), class = c(
    "oba_economizer_error", if (code == "not_implemented") "oba_not_implemented",
    "error", "condition"
  )))
}

.oba_econ_envelope <- function(error) {
  fields <- unclass(error)
  value <- list(code = fields$code, path = fields$path, message = fields$message)
  if (!is.null(fields$sqlstate)) value$sqlstate <- fields$sqlstate
  list(error = value)
}

.oba_econ_pointer <- function(prefix, key) {
  .oba_ac_join(prefix, "/", .oba_ac_pointer(key))
}

.oba_econ_object <- function(value, lexical) {
  .oba_ac_object(value, lexical) || (!lexical && typeof(value) == "list" &&
                                       is.null(attributes(value)) && length(value) == 0L)
}

.oba_econ_shape <- function(value, fields, lexical) {
  .oba_econ_object(value, lexical) &&
    length(.oba_ac_keys(value, lexical)) == length(fields) &&
    all(vapply(fields, function(key) .oba_ac_has(value, key, lexical), FALSE))
}

.oba_econ_nonblank <- function(value, lexical) {
  points <- .oba_ac_points(value, lexical)
  whitespace <- c(9:13, 28:32, 133, 160, 5760, 8192:8202, 8232, 8233, 8239, 8287, 12288)
  !is.null(points) && any(!points %in% whitespace)
}

.oba_econ_equal <- function(value, expected, lexical) {
  .oba_ac_text(value, lexical) && .oba_ac_equal(value, expected)
}

.oba_econ_cell <- function(value, lexical) {
  number <- .oba_ac_number(value, lexical)
  if (is.finite(number)) number else NA_real_
}

.oba_econ_parse <- function(value) {
  tryCatch(.oba_ac_json_parse(value), oba_aircx_error = function(e) {
    .oba_econ_error("invalid_input", "Expected complete scalar-Unicode UTF8 JSON", "/input")
  })
}

.oba_econ_op <- function(a, b, operator) {
  tryCatch(.oba_source_op(a, b, operator), oba_source_error = function(e) {
    if (!unclass(e)$code %in% c("float_overflow", "float_underflow")) stop(e)
    .oba_econ_error(
      "source_execution_error", "SQLSTATE22003: source float8 arithmetic range", "", "22003"
    )
  })
}
