# Exact owned result fields; no screening arithmetic or oracle construction.
screening_same <- function(actual, expected) {
  if (is.null(actual) || is.null(expected)) {
    return(identical(actual, expected))
  }
  if (is.list(actual) && is.list(expected)) {
    if (length(actual) != length(expected)) {
      return(FALSE)
    }
    if (!is.null(names(actual)) || !is.null(names(expected))) {
      if (
        !setequal(names(actual), names(expected)) ||
          anyDuplicated(names(actual)) || anyDuplicated(names(expected))
      ) {
        return(FALSE)
      }
      return(all(vapply(names(expected), function(key) {
        screening_same(actual[[key]], expected[[key]])
      }, FALSE)))
    }
    return(all(vapply(seq_along(expected), function(i) {
      screening_same(actual[[i]], expected[[i]])
    }, FALSE)))
  }
  if (is.numeric(actual) && is.numeric(expected)) {
    return(identical(as.double(actual), as.double(expected), num.eq = FALSE))
  }
  identical(actual, expected)
}

screening_differences <- function(actual, expected) {
  if (!is.null(expected$error)) {
    if (is.null(actual$error)) {
      return("error: expected original source refusal")
    }
    keys <- names(expected$error)
    return(vapply(keys[!vapply(keys, function(key) {
      key %in% names(actual$error) &&
        screening_same(actual$error[[key]], expected$error[[key]])
    }, FALSE)], function(key) paste0("error.", key), ""))
  }
  fields <- c("profileId", "raw", "confirmed", "summary", "sourceSummary")
  if (
    !is.list(actual) || !setequal(names(actual), fields) ||
      anyDuplicated(names(actual))
  ) {
    return("output: exactly five source-screening fields required")
  }
  if (
    !is.list(expected) || !setequal(names(expected), fields) ||
      anyDuplicated(names(expected))
  ) {
    stop("Expected source-screening body must own exactly five fields")
  }
  fields[!vapply(fields, function(key) {
    screening_same(actual[[key]], expected[[key]])
  }, FALSE)]
}
