.oba_vp_dataframe <- function(frame) {
  if (!is.data.frame(frame)) {
    return(frame)
  }
  if (anyNA(names(frame))) .oba_vp_error("invalid_configuration", "/frame/columns")
  if (anyDuplicated(names(frame))) .oba_vp_error("missing_column", "/frame/columns")
  columns <- lapply(setdiff(names(frame), c("timestamp_utc", "equipment_id")), function(key) {
    .oba_vp_get(frame, key)
  })
  names(columns) <- setdiff(names(frame), c("timestamp_utc", "equipment_id"))
  result <- list(columns = columns)
  if ("timestamp_utc" %in% names(frame)) result$timestamps <- .oba_vp_get(frame, "timestamp_utc")
  if ("equipment_id" %in% names(frame)) result$equipment_ids <- .oba_vp_get(frame, "equipment_id")
  result
}

.oba_vp_frame <- function(frame, registry, hardware, lexical = FALSE) {
  frame <- .oba_vp_dataframe(frame)
  if (!.oba_vp_object(frame, lexical)) .oba_vp_error("invalid_configuration", "/frame")
  columns <- .oba_vp_required(frame, "columns", "missing_column", "/frame", lexical)
  if (!.oba_vp_object(columns, lexical)) .oba_vp_error("invalid_configuration", "/frame/columns")
  for (column in registry$roles) {
    if (!.oba_vp_has(columns, column, lexical)) {
      .oba_vp_error("missing_column", .oba_vp_pointer("/frame/columns", column))
    }
  }
  timestamps <- .oba_vp_required(frame, "timestamps", "missing_column", "/frame", lexical)
  equipment <- .oba_vp_required(frame, "equipment_ids", "missing_column", "/frame", lexical)
  if (!.oba_vp_array(timestamps)) .oba_vp_error("invalid_configuration", "/frame/timestamps")
  if (!.oba_vp_array(equipment)) .oba_vp_error("invalid_configuration", "/frame/equipment_ids")
  count <- length(timestamps)
  if (length(equipment) != count) .oba_vp_error("invalid_configuration", "/frame/equipment_ids")
  for (key in .oba_vp_ordered_keys(columns, lexical)) {
    values <- .oba_vp_get(columns, key, lexical)
    if (!.oba_vp_array(values) || length(values) != count) {
      .oba_vp_error("invalid_configuration", .oba_vp_pointer("/frame/columns", key))
    }
  }
  .oba_vp_extras(
    frame, c("timestamps", "columns", "equipment_ids"), "invalid_configuration",
    "/frame", lexical
  )
  for (i in seq_len(count)) {
    value <- equipment[[i]]
    if (!.oba_vp_string(value, lexical) || !.oba_vp_text_equal(value, hardware)) {
      .oba_vp_error("invalid_binding", paste0("/frame/equipment_ids/", i - 1L))
    }
  }
  list(timestamps = timestamps, columns = columns, count = count)
}
