.oba_s6_cell <- function(value) {
  if (
    !is.numeric(value) || is.logical(value) || length(value) != 1 ||
      !is.finite(value)
  ) {
    return(NA_real_)
  }
  as.double(value)
}

.oba_s6_frame <- function(definition, data, binding) {
  if (
    !is.data.frame(data) || anyDuplicated(names(data)) || anyNA(names(data)) ||
      any(!nzchar(names(data)))
  ) {
    .oba_s6_error(
      "invalid_input", "Expected a data frame with unique nonempty columns",
      "/columns"
    )
  }
  for (role in names(binding$sourceRoleColumns)) {
    if (!role %in% names(data)) {
      .oba_s6_error(
        "missing_column", "Missing explicitly bound column",
        paste0("/columns/", role)
      )
    }
  }
  if ("equipment_id" %in% names(data) && any(!vapply(data$equipment_id, function(x) {
    is.character(x) && length(x) == 1 && !is.na(x) && identical(x, binding$equipmentId)
  }, FALSE))) {
    .oba_s6_error(
      "invalid_input", "Equipment labels differ from the explicit binding",
      "/columns/equipment_id"
    )
  }
  if (!"timestamp_utc" %in% names(data)) {
    .oba_s6_error(
      "invalid_timestamp", "Expected an explicit timestamp_utc column",
      "/rows/0/timestamp_utc"
    )
  }
  ticks <- lapply(seq_len(nrow(data)), function(i) {
    stamp <- if (is.list(data$timestamp_utc)) data$timestamp_utc[[i]] else data$timestamp_utc[i]
    tryCatch(.oba_source_clock(stamp), oba_source_error = function(e) {
      code <- if (e$code == "invalid_number") "invalid_timestamp" else e$code
      .oba_s6_error(code, e$message, paste0("/rows/", i - 1, "/timestamp_utc"))
    })
  })
  intervals <- tryCatch(.oba_source_intervals(ticks), oba_source_error = function(e) {
    .oba_s6_error(e$code, e$message, e$path)
  })
  roles <- vapply(c(definition$roles$required, definition$roles$optional), function(x) x$name, "")
  rows <- lapply(seq_len(nrow(data)), function(i) {
    stats::setNames(lapply(roles, function(role) {
      if (role %in% names(binding$sourceRoleColumns)) .oba_s6_cell(data[[role]][[i]]) else NA_real_
    }), roles)
  })
  list(rows = rows, holds = intervals$holds, gaps = intervals$gaps)
}
