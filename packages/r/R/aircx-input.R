.oba_ac_required_columns <- function(config) {
  result <- list(config$identity)
  cohorts <- c(
    list(config$proof$cohort), config$cohorts,
    Filter(function(target) !isTRUE(target$absent), config$targets)
  )
  for (cohort in cohorts) {
    for (member in cohort$members) {
      if (!any(vapply(result, function(column) .oba_ac_equal(column, member$column), FALSE))) {
        result[length(result) + 1L] <- list(member$column)
      }
    }
  }
  result
}

.oba_ac_input <- function(frame, config, daily) {
  lexical <- config$lexical
  if (!.oba_ac_object(frame, lexical) || length(.oba_ac_keys(frame, lexical)) != 2L ||
        !.oba_ac_has(frame, "columns", lexical) || !.oba_ac_has(frame, "rows", lexical)) {
    .oba_ac_error("invalid_shape", "/input")
  }
  columns <- .oba_ac_array(.oba_ac_get(frame, "columns", lexical), lexical, columns = TRUE)
  if (is.null(columns) || !all(vapply(columns, .oba_ac_text, FALSE,
        lexical = lexical,
        nonempty = TRUE
      ))) {
    .oba_ac_error("invalid_shape", "/input/columns")
  }
  for (i in seq_along(columns)) {
    if (i > 1L && any(vapply(columns[seq_len(i - 1L)], function(old) {
      .oba_ac_equal(
        old,
        columns[[i]]
      )
    }, FALSE))) {
      .oba_ac_error("invalid_shape", "/input/columns")
    }
  }
  missing <- list()
  for (column in .oba_ac_required_columns(config)) {
    if (!any(vapply(columns, function(value) .oba_ac_equal(value, column), FALSE))) {
      missing[length(missing) + 1L] <- list(.oba_ac_join(
        "/input/columns/",
        .oba_ac_pointer(column)
      ))
    }
  }
  if (length(missing)) {
    first <- missing[[1L]]
    for (path in missing) if (.oba_ac_string_compare(path, first) < 0) first <- path
    .oba_ac_error("missing_column", first)
  }
  rows <- .oba_ac_array(.oba_ac_get(frame, "rows", lexical), lexical)
  if (is.null(rows) || length(rows) > 9007199254740991) {
    .oba_ac_error(
      "invalid_shape",
      "/input/rows"
    )
  }
  values <- vector("list", length(rows))
  for (i in seq_along(rows)) {
    row <- rows[[i]]
    here <- paste0("/input/rows/", .oba_ac_digits(i - 1L))
    if (!.oba_ac_object(row, lexical) || length(.oba_ac_keys(row, lexical)) != 2L ||
      !.oba_ac_has(row, "values", lexical) ||
      (.oba_ac_has(row, "timestampUtc", lexical) == .oba_ac_has(
        row, "epochMicroseconds",
        lexical
      ))) {
      .oba_ac_error("invalid_shape", here)
    }
    value <- .oba_ac_get(row, "values", lexical)
    if (!.oba_ac_object(value, lexical)) .oba_ac_error("invalid_shape", paste0(here, "/values"))
    keys <- .oba_ac_keys(value, lexical)
    valid <- length(keys) == length(columns) && all(vapply(keys, function(key) {
      any(vapply(columns, function(column) .oba_ac_equal(key, column), FALSE))
    }, FALSE))
    if (!valid || !all(vapply(.oba_ac_values(value, lexical), .oba_ac_scalar, FALSE,
          lexical = lexical
        ))) {
      .oba_ac_error("invalid_shape", paste0(here, "/values"))
    }
    values[i] <- list(value)
  }
  labels <- lapply(values, .oba_ac_get, key = config$identity, lexical = lexical)
  for (i in seq_along(labels)) {
    if (!.oba_ac_text(labels[[i]], lexical)) {
      .oba_ac_error("invalid_shape", .oba_ac_join(
        "/input/rows/", .oba_ac_digits(i - 1L),
        "/values/", .oba_ac_pointer(config$identity)
      ))
    }
  }
  if (length(labels)) {
    for (i in seq_along(labels)) {
      if (!.oba_ac_equal(labels[[i]], labels[[1L]])) {
        .oba_ac_error("mixed_equipment", .oba_ac_join(
          "/input/rows/", .oba_ac_digits(i - 1L),
          "/values/", .oba_ac_pointer(config$identity)
        ))
      }
    }
    if (!.oba_ac_equal(labels[[1L]], config$equipment)) {
      .oba_ac_error("equipment_identity_mismatch", .oba_ac_join(
        "/input/rows/0/values/",
        .oba_ac_pointer(config$identity)
      ))
    }
  }
  prepared <- vector("list", length(rows))
  previous <- NULL
  for (i in seq_along(rows)) {
    path <- paste0("/input/rows/", .oba_ac_digits(i - 1L), "/timestamp")
    clock <- .oba_ac_row_clock(rows[[i]], lexical, config$zone, daily, path)
    if (!is.null(previous) && .oba_ac_i_cmp(clock$tick, previous) <=
          0) {
      .oba_ac_error("invalid_timestamp", path)
    }
    previous <- clock$tick
    prepared[i] <- list(list(clock = clock, values = values[[i]], index = i - 1L))
  }
  prepared
}
