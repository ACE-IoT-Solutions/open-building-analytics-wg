.oba_s6_wire_frame <- function(definition, input, binding) {
  if (!.oba_s6_wire_shape(input, c("timestamps", "columns"))) {
    .oba_s6_wire_error("invalid_input", "Expected timestamps and columns", "/input")
  }
  stamps <- .oba_ac_array(.oba_s6_wire_get(input, "timestamps"), TRUE)
  columns <- .oba_s6_wire_get(input, "columns")
  if (is.null(stamps) || !.oba_ac_object(columns, TRUE)) {
    .oba_s6_wire_error("invalid_input", "Expected column arrays and explicit clocks", "/input")
  }
  keys <- .oba_s6_wire_keys(columns)
  arrays <- .oba_ac_values(columns, TRUE)
  for (i in seq_along(keys)) {
    points <- .oba_ac_points(keys[[i]], TRUE)
    array <- .oba_ac_array(arrays[[i]], TRUE)
    if (!length(points) || is.null(array) || length(array) != length(stamps)) {
      .oba_s6_wire_error(
        "invalid_input", "Expected nonempty column names and equal-length arrays",
        .oba_s6_wire_pointer("/columns", keys[[i]])
      )
    }
  }
  mapping <- .oba_s6_wire_get(binding, "sourceRoleColumns")
  for (key in .oba_s6_wire_keys(mapping)) {
    if (!.oba_s6_wire_has(columns, key)) {
      .oba_s6_wire_error(
        "missing_column", "Missing explicitly bound column", .oba_s6_wire_pointer("/columns", key)
      )
    }
  }
  if (.oba_s6_wire_has(columns, "equipment_id")) {
    equipment <- .oba_ac_array(.oba_s6_wire_get(columns, "equipment_id"), TRUE)
    identity <- .oba_s6_wire_get(binding, "equipmentId")
    if (!all(vapply(equipment, function(x) .oba_ac_equal(x, identity), FALSE))) {
      .oba_s6_wire_error(
        "invalid_input", "Equipment labels differ from the explicit binding",
        "/columns/equipment_id"
      )
    }
  }
  ticks <- lapply(seq_along(stamps), function(i) .oba_s6_wire_tick(stamps[[i]], i))
  intervals <- tryCatch(.oba_source_intervals(ticks), oba_source_error = function(e) {
    fields <- unclass(e)
    .oba_s6_wire_error(
      fields[["code", exact = TRUE]], fields[["message", exact = TRUE]],
      fields[["path", exact = TRUE]]
    )
  })
  roles <- vapply(c(definition$roles$required, definition$roles$optional), function(x) x$name, "")
  selected <- lapply(roles, function(role) {
    if (.oba_s6_wire_has(mapping, role)) {
      .oba_ac_array(.oba_s6_wire_get(columns, role), TRUE)
    } else {
      rep(list(NULL), length(stamps))
    }
  })
  rows <- lapply(seq_along(stamps), function(i) {
    stats::setNames(lapply(selected, function(column) .oba_s6_wire_cell(column[[i]])), roles)
  })
  list(rows = rows, holds = intervals$holds, gaps = intervals$gaps)
}
