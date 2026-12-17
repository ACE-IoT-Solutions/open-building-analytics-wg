# Number lexemes remain deferred; lexical strings and containers are byte-owned.
.oba_vp_json_parse <- function(text) {
  .oba_vp_json_bytes(.oba_vp_transport_bytes(text))
}

.oba_vp_json_write <- function(value, lexical = FALSE) {
  if (is.null(value)) {
    return("null")
  }
  if (.oba_vp_wire_string(value)) {
    return(.oba_vp_text_json(value))
  }
  if (lexical && inherits(value, "oba_vp_number_token")) {
    return(unclass(value))
  }
  if (is.list(value)) {
    object <- .oba_vp_wire_object(value) || !is.null(names(value)) ||
      inherits(value, "oba_vp_json_object")
    values <- if (object) .oba_vp_map_values(value, TRUE) else value
    parts <- vapply(values, .oba_vp_json_write, "", lexical = lexical)
    if (object && length(values) > 0L) {
      keys <- vapply(.oba_vp_key_list(value, TRUE), .oba_vp_text_json, "")
      parts <- paste0(keys, ":", parts)
    }
    return(paste0(
      if (object) "{" else "[", paste0(parts, collapse = ","),
      if (object) "}" else "]"
    ))
  }
  if (length(value) != 1L) {
    return(.oba_vp_json_write(as.list(value), lexical))
  }
  if (is.na(value)) {
    return("null")
  }
  if (is.logical(value)) {
    return(if (value) "true" else "false")
  }
  if (.oba_vp_real(value)) {
    if (!is.finite(value)) stop("nonfinite VPACC output", call. = FALSE)
    if (value == 0 && is.infinite(1 / value) && 1 / value < 0) {
      return("-0.0")
    }
    return(.oba_vp_decimal(value))
  }
  if (.oba_vp_string(value)) {
    return(.oba_vp_text_json(value))
  }
  stop("unsupported VPACC output kind", call. = FALSE)
}
