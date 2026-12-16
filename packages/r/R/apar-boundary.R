.oba_apar_error <- function(code, path, message) {
  stop(structure(
    list(message = paste0(code, " ", path, ": ", message), call = NULL, code = code, path = path),
    class = c(
      "oba_apar_error", if (identical(code, "not_implemented")) "oba_not_implemented",
      "error", "condition"
    )
  ))
}

.oba_apar_config_error <- function(path, message = "invalid APAR configuration") {
  .oba_apar_error("invalid_configuration", path, message)
}

.oba_apar_number <- function(x) {
  if (!is.object(x) && is.numeric(x) && !is.complex(x) && is.null(dim(x)) &&
        length(x) == 1L && is.finite(x)) {
    as.double(x)
  } else {
    NA_real_
  }
}

.oba_apar_object <- function(x, allowed, required, path) {
  valid <- is.list(x) && !is.object(x) && !identical(attr(x, "oba_json_kind"), "array") &&
    is.null(dim(x)) &&
    (!length(x) || (!is.null(names(x)) && !anyNA(names(x)) &&
                      !anyDuplicated(names(x))))
  if (!valid) .oba_apar_config_error(path, "expected an object")
  keys <- names(x)
  if (is.null(keys)) keys <- character()
  unknown <- sort(setdiff(keys, allowed), method = "radix")
  if (length(unknown)) .oba_apar_config_error(paste0(path, "/", .oba_pointer(unknown[1])))
  missing <- sort(setdiff(required, keys), method = "radix")
  if (length(missing)) .oba_apar_config_error(paste0(path, "/", .oba_pointer(missing[1])))
  invisible(x)
}

.oba_apar_text <- function(x, path) {
  if (is.object(x) || !is.character(x) || length(x) != 1L || is.na(x) || !nzchar(x)) {
    .oba_apar_config_error(path, "expected a nonempty string")
  }
  x
}

.oba_apar_array <- function(x) {
  !is.object(x) && !identical(attr(x, "oba_json_kind"), "object") &&
    is.null(dim(x)) && is.null(names(x)) &&
    (is.atomic(x) || is.list(x)) && !is.null(x)
}

.oba_apar_cell <- function(columns, name, row) {
  columns[[name, exact = TRUE]][[row]]
}

.oba_apar_input_shape <- function(inputs, binding, description) {
  valid <- is.list(inputs) && !is.object(inputs) && !is.null(names(inputs)) &&
    !anyDuplicated(names(inputs)) && setequal(names(inputs), c("timestamps", "columns"))
  if (!valid) .oba_apar_error("invalid_input", "/", "expected timestamps and columns")
  times <- inputs[["timestamps", exact = TRUE]]
  columns <- inputs[["columns", exact = TRUE]]
  if (!.oba_apar_array(times)) {
    .oba_apar_error("invalid_input", "/timestamps", "expected a timestamp array")
  }
  valid <- is.list(columns) && !is.object(columns) &&
    !identical(attr(columns, "oba_json_kind"), "array") &&
    (!length(columns) || (!is.null(names(columns)) && !anyNA(names(columns)) &&
                            !anyDuplicated(names(columns)) && all(nzchar(names(columns)))))
  if (!valid) .oba_apar_error("invalid_input", "/columns", "expected named columns")
  column_names <- names(columns)
  if (is.null(column_names)) column_names <- character()
  for (name in sort(column_names, method = "radix")) {
    if (!.oba_apar_array(columns[[name]]) || length(columns[[name]]) != length(times)) {
      .oba_apar_error(
        "invalid_input", paste0("/columns/", .oba_pointer(name)),
        "column shape differs from timestamps"
      )
    }
  }
  missing <- sort(setdiff(.oba_apar_required_columns(binding, description), column_names),
    method = "radix"
  )
  if (length(missing)) {
    .oba_apar_error(
      "missing_column",
      paste0("/columns/", .oba_pointer(missing[1])), "bound column is missing"
    )
  }
  labels <- columns[["equipment_id", exact = TRUE]]
  if (!is.null(labels)) {
    valid <- vapply(labels, function(x) {
      !is.object(x) && is.character(x) &&
        length(x) == 1L && !is.na(x) && nzchar(x)
    }, FALSE)
    if (!all(valid)) {
      .oba_apar_error(
        "invalid_equipment", "/columns/equipment_id",
        "hardware labels must be nonempty strings"
      )
    }
    if (length(unique(unlist(labels))) > 1L) {
      .oba_apar_error("mixed_equipment", "/columns/equipment_id", "multiple hardware labels")
    }
    if (length(labels) && !identical(labels[[1]], binding$equipmentId)) {
      .oba_apar_error(
        "equipment_identity_mismatch", "/columns/equipment_id",
        "hardware differs from binding"
      )
    }
  }
  list(timestamps = times, columns = columns)
}

.oba_apar_input <- function(inputs, binding, description) {
  shaped <- .oba_apar_input_shape(inputs, binding, description)
  times <- shaped$timestamps
  columns <- shaped$columns
  numeric_times <- numeric(length(times))
  for (i in seq_along(times)) {
    value <- .oba_apar_number(times[[i]])
    if (is.na(value) || (i > 1L && value <= numeric_times[i - 1L])) {
      .oba_apar_error(
        "invalid_timestamp", paste0("/rows/", i - 1L, "/timestamp"),
        "timestamps must be finite numerical values in strictly increasing order"
      )
    }
    numeric_times[i] <- value
  }
  list(timestamps = numeric_times, columns = columns)
}
