.oba_apar_normalize <- function(source, columns, row) {
  keys <- c(h = "heatingColumn", c = "coolingColumn", d = "mixingColumn")
  values <- stats::setNames(rep(NA_real_, 3L), names(keys))
  reasons <- stats::setNames(rep(NA_character_, 3L), names(keys))
  for (symbol in names(keys)) {
    column <- source[[keys[[symbol]]]]
    if (is.null(column)) next
    value <- .oba_apar_number(.oba_apar_cell(columns, column, row))
    if (is.na(value)) {
      reasons[[symbol]] <- "missing_command"
    } else if (value < 0 || value > 100) {
      reasons[[symbol]] <- "invalid_command"
    } else {
      values[[symbol]] <- value / 100
      if (symbol == "d") {
        endpoint <- source$minimumMixingCommand
        minimum <- if (!is.null(endpoint$constant)) {
          endpoint$constant
        } else if (!is.null(endpoint$column)) {
          .oba_apar_number(.oba_apar_cell(columns, endpoint$column, row))
        } else {
          NA_real_
        }
        if (is.na(minimum)) {
          reasons[[symbol]] <- "missing_endpoint"
          values[[symbol]] <- NA_real_
        } else if (minimum < 0 || minimum >= 100) {
          reasons[[symbol]] <- "invalid_endpoint"
          values[[symbol]] <- NA_real_
        } else {
          values[[symbol]] <- (value - minimum) / (100 - minimum)
        }
      }
    }
  }
  list(values = values, reasons = reasons)
}

.oba_apar_classify_values <- function(occupied, normalized, tolerances) {
  result <- list(occupied = NA_real_, mode = NA_real_, normalized = numeric(), reason = NULL)
  value <- .oba_apar_number(occupied)
  if (is.na(value)) {
    result$reason <- "unknown_occupancy"
  } else if (!value %in% c(0, 1)) {
    result$reason <- "invalid_occupancy"
  } else if (value == 0) {
    result$occupied <- 0
    result$reason <- "unoccupied"
  } else {
    result$occupied <- 1
    reasons <- normalized$reasons
    if (any(!is.na(reasons))) {
      # Missing commands precede endpoints, and invalid commands precede endpoints.
      precedence <- c("missing_command", "invalid_command", "missing_endpoint", "invalid_endpoint")
      result$reason <- precedence[precedence %in% reasons][1]
    } else if (anyNA(normalized$values)) {
      result$reason <- "missing_command"
    } else {
      h <- normalized$values[["h"]]
      c <- normalized$values[["c"]]
      d <- normalized$values[["d"]]
      eh <- tolerances$heating
      ec <- tolerances$cooling
      ed <- tolerances$mixing
      result$mode <- if (h > eh && d < ed && c < ec) {
        1
      } else if (h < eh && ed < d && d < 1 - ed && c < ec) {
        2
      } else if (h < eh && d > 1 - ed && c > ec) {
        3
      } else if (h < eh && d < ed && c > ec) {
        4
      } else {
        5
      }
      result$normalized <- normalized$values
    }
  }
  result
}

.oba_apar_context <- function(binding, columns, row) {
  occupied <- .oba_apar_cell(columns, binding$occupancyColumn, row)
  source <- if (identical(binding$mode$kind, "derived")) binding$mode else binding$commands
  normalized <- .oba_apar_normalize(source, columns, row)
  if (identical(binding$mode$kind, "derived")) {
    return(.oba_apar_classify_values(occupied, normalized, binding$tolerances))
  }
  value <- .oba_apar_number(occupied)
  result <- list(occupied = NA_real_, mode = NA_real_, normalized = numeric(), reason = NULL)
  if (is.na(value)) {
    result$reason <- "unknown_occupancy"
  } else if (!value %in% c(0, 1)) {
    result$reason <- "invalid_occupancy"
  } else if (value == 0) {
    result$occupied <- 0
    result$reason <- "unoccupied"
  } else {
    result$occupied <- 1
    mode <- .oba_apar_number(.oba_apar_cell(columns, binding$mode$column, row))
    if (is.na(mode)) {
      result$reason <- "missing_mode"
    } else if (!mode %in% 1:5) {
      result$reason <- "invalid_mode"
    } else {
      result$mode <- mode
    }
  }
  result
}

.oba_apar_current <- function(description, binding, columns, row) {
  normalized <- .oba_apar_normalize(binding$commands, columns, row)
  values <- stats::setNames(rep(NA_real_, length(description$symbols)), description$symbols)
  for (symbol in description$symbols) {
    if (symbol %in% c("h", "c", "d")) {
      values[[symbol]] <- normalized$values[[symbol]]
    } else {
      values[[symbol]] <- .oba_apar_number(.oba_apar_cell(
        columns,
        description$roles[[symbol]], row
      ))
    }
  }
  if (description$changeover) {
    values <- c(values, co = .oba_apar_number(.oba_apar_cell(
      columns,
      "apar_economizer_changeover_temperature", row
    )))
  }
  list(values = values, normalized = normalized$values)
}
