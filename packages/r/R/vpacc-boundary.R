.oba_vp_policy <- function() "oba-vpacc-6964-corrected-60s-v1"

.oba_vp_ids <- function() {
  c("vpacc.airflow", "vpacc.zone-temperature", "vpacc.reheat-differential")
}

.oba_vp_error <- function(code, path) {
  display <- if (.oba_vp_wire_string(path)) .oba_vp_text_json(path) else path
  stop(structure(list(message = paste(code, display), call = NULL, code = code, path = path),
    class = c("oba_vpacc_error", "error", "condition")
  ))
}

.oba_vp_pointer <- function(path, key) {
  escaped <- unlist(lapply(.oba_vp_text_points(key), function(point) {
    if (point == 126L) c(126L, 48L) else if (point == 47L) c(126L, 49L) else point
  }), use.names = FALSE)
  .oba_vp_text(c(.oba_vp_text_points(path), 47L, escaped))
}

.oba_vp_string <- function(value, lexical = FALSE) {
  if (lexical && .oba_vp_wire_string(value)) {
    return(TRUE)
  }
  is.character(value) && !is.object(value) && length(value) == 1L && !is.na(value)
}

.oba_vp_nonblank <- function(value, lexical = FALSE) {
  if (!.oba_vp_string(value, lexical)) {
    return(FALSE)
  }
  # Unicode White_Space25, shared by the adopted transport policy.
  whitespace <- c(9:13, 32, 133, 160, 5760, 8192:8202, 8232, 8233, 8239, 8287, 12288)
  points <- .oba_vp_text_points(value)
  length(points) > 0L && any(!points %in% whitespace)
}

.oba_vp_real <- function(value) {
  (is.double(value) || is.integer(value)) && !is.object(value) &&
    length(value) == 1L && !is.na(value)
}

.oba_vp_number <- function(value, lexical = FALSE) {
  if (lexical && inherits(value, "oba_vp_number_token")) {
    token <- unclass(value)
    number <- suppressWarnings(as.double(token))
    if (!is.na(number) && number == 0 && startsWith(token, "-")) number <- -abs(number)
    return(number)
  }
  if (.oba_vp_real(value)) as.double(value) else NA_real_
}

.oba_vp_object <- function(value, lexical = FALSE) {
  if (.oba_vp_wire_object(value)) {
    return(lexical)
  }
  is.list(value) && !inherits(value, "oba_vp_json_array") &&
    (!is.object(value) || inherits(value, "oba_vp_json_object")) &&
    (!length(value) || (!is.null(names(value)) && !anyNA(names(value)) &&
                          !anyDuplicated(names(value))))
}

.oba_vp_array <- function(value) {
  (is.list(value) && !inherits(value, "oba_vp_json_object") &&
     (!is.object(value) || inherits(value, "oba_vp_json_array")) && is.null(names(value))) ||
    (is.atomic(value) && !is.null(value) && !is.object(value) && is.null(dim(value)))
}

.oba_vp_keys <- function(value) {
  keys <- names(value)
  if (is.null(keys)) character() else keys
}

.oba_vp_get <- function(value, key, lexical = FALSE) {
  index <- .oba_vp_key_index(value, key, lexical)
  if (length(index) != 1L || is.na(index)) {
    return(NULL)
  }
  .oba_vp_map_values(value, lexical)[[index]]
}

.oba_vp_required <- function(value, key, code, path, lexical = FALSE) {
  if (!.oba_vp_has(value, key, lexical)) .oba_vp_error(code, .oba_vp_pointer(path, key))
  .oba_vp_get(value, key, lexical)
}

.oba_vp_extras <- function(value, keys, code, path, lexical = FALSE) {
  if (!(lexical && .oba_vp_wire_object(value)) && anyNA(.oba_vp_keys(value))) {
    .oba_vp_error(code, path)
  }
  for (key in .oba_vp_ordered_keys(value, lexical)) {
    if (!.oba_vp_text_in(key, keys)) .oba_vp_error(code, .oba_vp_pointer(path, key))
  }
  invisible(NULL)
}

.oba_vp_params <- function(params, lexical = FALSE) {
  if (is.null(params)) params <- list()
  if (!.oba_vp_object(params, lexical)) .oba_vp_error("invalid_parameter", "/params")
  floor <- 0
  if (.oba_vp_has(params, "coverageFloor", lexical)) {
    floor <- .oba_vp_number(.oba_vp_get(params, "coverageFloor", lexical), lexical)
    if (!is.finite(floor) || floor < 0 || floor > 1) {
      .oba_vp_error("invalid_parameter", "/params/coverageFloor")
    }
  }
  .oba_vp_extras(params, "coverageFloor", "invalid_parameter", "/params", lexical)
  floor
}
