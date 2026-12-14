.oba_classify_row <- function(binding, values) {
  row <- function(state = NULL, assessment = "unknown", reason = NULL, input = NULL) {
    list(state = state, assessment = assessment, reason = reason, input = input)
  }
  proof <- values[[binding$proof]]
  if (is.na(proof)) {
    return(row(reason = "run_proof_unknown", input = binding$proof))
  }
  if (binding$source == "command" && (proof < 0 || proof > 100)) {
    return(row(reason = "invalid_input", input = binding$proof))
  }
  if (proof <= binding$threshold) {
    return(row(assessment = "equipment_off", reason = "run_proof_false"))
  }
  if (binding$mode == "supplied") {
    value <- values[[binding$state]]
    if (is.na(value)) {
      return(row(reason = "missing_input", input = binding$state))
    }
    if (!value %in% 1:5) {
      return(row(reason = "invalid_state", input = binding$state))
    }
    return(row(as.integer(value), "classified"))
  }
  percent <- sort(unique(c(
    binding$heat, binding$cool, binding$damper,
    binding$endpoint$column
  )), method = "radix")
  for (column in percent) {
    value <- values[[column]]
    if (is.na(value)) {
      return(row(reason = "missing_input", input = column))
    }
    if (value < 0 || value > 100) {
      return(row(reason = "invalid_input", input = column))
    }
  }
  heat <- if (is.null(binding$heat)) 0 else values[[binding$heat]]
  cool <- if (is.null(binding$cool)) 0 else values[[binding$cool]]
  damper <- values[[binding$damper]]
  minimum <- 0
  full <- 100
  if (!is.null(binding$endpoint)) {
    endpoint <- binding$endpoint
    minimum <- if (is.null(endpoint$column)) endpoint$constant else values[[endpoint$column]]
    if (binding$topology == "return_fan") full <- 0
  }
  matches <- integer()
  if (heat > 0 && cool == 0 && damper == minimum) matches <- c(matches, 1L)
  if (heat == 0 && cool == 0 && min(minimum, full) < damper && damper < max(minimum, full)) {
    matches <- c(matches, 2L)
  }
  if (heat == 0 && cool > 0 && damper == full) matches <- c(matches, 3L)
  if (heat == 0 && cool > 0 && damper == minimum) matches <- c(matches, 4L)
  if (length(matches) > 1L) {
    return(row(reason = "ambiguous_state"))
  }
  row(if (length(matches)) matches[1L] else 5L, "classified")
}

#' Classify explicitly bound G36 operating states
#' @param binding Named binding list following g36-mzvav-state-1.
#' @param inputs Named list of numeric UTC Unix-second timestamps and aligned
#'   named columns. Non-numeric cells are missing; no string coercion occurs.
#' @return A list containing rows, or an error with stable code and JSON pointer.
#' @export
oba_classify_operating_state <- function(binding, inputs) {
  tryCatch(
    {
      compiled <- .oba_binding(binding)
      if (!is.list(inputs) || is.null(names(inputs))) .oba_binding_error("invalid_input_shape", "")
      columns <- inputs$columns
      times <- inputs$timestamps
      invalid <- !is.list(columns) || (length(columns) && is.null(names(columns)))
      if (invalid || anyNA(names(columns)) || anyDuplicated(names(columns))) {
        .oba_binding_error("invalid_input_shape", "/columns")
      }
      missing <- setdiff(compiled$columns, names(columns))
      if (length(missing)) {
        paths <- paste0("/columns/", .oba_pointer(missing))
        .oba_binding_error("missing_column", sort(paths, method = "radix")[1L])
      }
      if (!.oba_vector(times)) .oba_binding_error("invalid_input_shape", "/timestamps")
      malformed <- names(columns)[!vapply(columns, function(x) {
        .oba_vector(x) && length(x) == length(times)
      }, FALSE)]
      if (length(malformed)) {
        paths <- paste0("/columns/", .oba_pointer(malformed))
        .oba_binding_error("invalid_input_shape", sort(paths, method = "radix")[1L])
      }
      previous <- NA_real_
      timestamps <- rep(NA_real_, length(times))
      for (i in seq_along(times)) {
        value <- .oba_scalar(times[[i]])
        if (is.na(value) || (!is.na(previous) && value <= previous)) {
          .oba_binding_error("invalid_timestamp", paste0("/rows/", i - 1L))
        }
        previous <- value
        timestamps[i] <- value
      }
      rows <- lapply(seq_along(timestamps), function(i) {
        values <- stats::setNames(vapply(compiled$columns, function(name) {
          .oba_scalar(columns[[name]][[i]])
        }, 0.0), compiled$columns)
        .oba_classify_row(compiled, values)
      })
      list(rows = rows)
    },
    oba_binding_error = function(e) list(error = list(code = e$code, path = e$path))
  )
}
