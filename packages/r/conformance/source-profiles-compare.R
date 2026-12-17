# Recursive wire-only comparison; no clock, predicate, duration or expected calculation.
source_profiles_same <- function(actual, expected, context, path = "") {
  if (is.null(actual) || is.null(expected)) {
    return(is.null(actual) && is.null(expected))
  }
  object_a <- context$object(actual, TRUE)
  object_e <- context$object(expected, TRUE)
  if (object_a || object_e) {
    if (!(object_a && object_e)) {
      return(FALSE)
    }
    keys <- context$keys(expected, TRUE)
    if (length(keys) != length(context$keys(actual, TRUE))) {
      return(FALSE)
    }
    return(all(vapply(keys, function(key) {
      context$has(actual, key, TRUE) && source_profiles_same(
        context$get(actual, key, TRUE),
        context$get(expected, key, TRUE), context, paste0(path, "/", context$text(key))
      )
    }, FALSE)))
  }
  array_a <- context$array(actual, TRUE)
  array_e <- context$array(expected, TRUE)
  if (!is.null(array_a) || !is.null(array_e)) {
    if (is.null(array_a) || is.null(array_e) || length(array_a) != length(array_e)) {
      return(FALSE)
    }
    if (path == "/source_summary") {
      if (!all(vapply(c(array_a, array_e), context$object, FALSE, lexical = TRUE))) {
        return(FALSE)
      }
      ids_a <- lapply(array_a, function(row) context$get(row, "equipment_id", TRUE))
      ids_e <- lapply(array_e, function(row) context$get(row, "equipment_id", TRUE))
      if (!all(vapply(c(ids_a, ids_e), function(id) {
        context$owned(id, "oba_aircx_string", TRUE) && length(unclass(id)) > 0L
      }, FALSE))) {
        return(FALSE)
      }
      for (i in seq_along(ids_e)) {
        if (!context$owned(ids_e[[i]], "oba_aircx_string", TRUE)) {
          return(FALSE)
        }
        match_a <- which(vapply(ids_a, context$equal, FALSE, right = ids_e[[i]]))
        match_e <- which(vapply(ids_e, context$equal, FALSE, right = ids_e[[i]]))
        if (length(match_a) != 1L || length(match_e) != 1L ||
          !source_profiles_same(
            array_a[[match_a]], array_e[[i]], context,
            paste0(path, "/", i - 1L)
          )) {
          return(FALSE)
        }
      }
      return(TRUE)
    }
    return(all(vapply(seq_along(array_e), function(i) {
      source_profiles_same(
        array_a[[i]],
        array_e[[i]], context, paste0(path, "/", i - 1L)
      )
    }, FALSE)))
  }
  number_a <- context$owned(actual, "oba_aircx_number", TRUE)
  number_e <- context$owned(expected, "oba_aircx_number", TRUE)
  if (number_a || number_e) {
    if (!(number_a && number_e)) {
      return(FALSE)
    }
    if (grepl("\\A/timeline/[0-9]+/(raw_fault|proof_active|gap_after|confirmed)\\z", path,
      perl = TRUE
    )) {
      if (!grepl("\\A-?[0-9]+\\z", unclass(actual)$token, perl = TRUE) ||
            !grepl("\\A-?[0-9]+\\z", unclass(expected)$token, perl = TRUE)) {
        return(FALSE)
      }
    }
    a <- context$number(actual, TRUE)
    b <- context$number(expected, TRUE)
    return(is.finite(a) && is.finite(b) && identical(
      writeBin(a, raw(), size = 8L, endian = "big"),
      writeBin(b, raw(), size = 8L, endian = "big")
    ))
  }
  if (context$owned(actual, "oba_aircx_string", TRUE) ||
        context$owned(expected, "oba_aircx_string", TRUE)) {
    return(context$equal(actual, expected))
  }
  identical(actual, expected)
}
