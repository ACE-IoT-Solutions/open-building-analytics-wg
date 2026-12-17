.oba_econ_array <- function(value, lexical) {
  array <- .oba_ac_array(value, lexical)
  if (!is.null(array)) {
    return(array)
  }
  if (!lexical && is.null(attr(value, "class")) && is.null(dim(value)) &&
        typeof(value) %in% c("integer", "double", "logical", "character", "complex")) {
    return(unname(as.list(value)))
  }
  NULL
}

.oba_econ_dataframe <- function(value, path = "/input") {
  if (!identical(attr(value, "class", exact = TRUE), "data.frame")) {
    return(value)
  }
  fields <- unclass(value)
  if (is.null(names(fields)) || anyNA(names(fields)) || anyDuplicated(names(fields)) ||
        !"timestamp_utc" %in% names(fields)) {
    .oba_econ_error("invalid_input", "Expected unique data-frame columns and timestamp_utc", path)
  }
  array <- function(column, clock = FALSE) {
    kind <- attr(column, "class", exact = TRUE)
    values <- if (is.null(kind)) column else unclass(column)
    if (!typeof(values) %in% c("integer", "double", "logical", "character", "complex", "list")) {
      return(NULL)
    }
    result <- lapply(seq_along(values), function(i) values[[i]])
    if (!is.null(kind)) {
      if (clock && identical(kind, c("POSIXct", "POSIXt"))) {
        zone <- attr(column, "tzone", exact = TRUE)
        result <- lapply(result, function(x) structure(x, class = kind, tzone = zone))
      } else {
        result <- rep(list(NULL), length(result))
      }
    }
    result
  }
  times <- array(fields[["timestamp_utc", exact = TRUE]], TRUE)
  columns <- lapply(fields[setdiff(names(fields), c("timestamp_utc", "equipment_id"))], array)
  result <- list(timestamps = times, columns = columns)
  if ("equipment_id" %in% names(fields)) {
    result$equipment_ids <- array(fields[["equipment_id", exact = TRUE]])
  }
  result
}

.oba_econ_tick <- function(value, path, lexical) {
  tryCatch(
    {
      text <- .oba_ac_character(value, lexical, ascii = TRUE)
      if (!is.null(text)) {
        return(.oba_source_clock_parse(text))
      }
      if (!lexical && identical(attr(value, "class", exact = TRUE), c("POSIXct", "POSIXt"))) {
        zone <- attr(value, "tzone", exact = TRUE)
        if (typeof(zone) != "character" || !is.null(attr(zone, "class")) || !length(zone) ||
              is.na(zone[1]) || !zone[1] %in% c("UTC", "GMT", "Etc/UTC")) {
          .oba_econ_error("invalid_timestamp", "POSIXct clock must explicitly be UTC", path)
        }
        value <- unclass(value)
        attributes(value) <- NULL
      }
      number <- .oba_ac_number(value, lexical)
      if (!is.finite(number)) {
        .oba_econ_error("invalid_timestamp", "Expected exact UTC coordinate", path)
      }
      .oba_source_clock_float(number)
    },
    oba_source_error = function(e) {
      .oba_econ_error("invalid_timestamp", "Clock is not an exact unique UTC microtick", path)
    }
  )
}

.oba_econ_frame <- function(value, definition, binding = NULL, lexical = FALSE) {
  weather <- is.null(binding)
  prefix <- if (weather) "/weather" else ""
  bad <- function() {
    .oba_econ_error(
      "invalid_input", "Malformed exact frame",
      if (weather) prefix else "/input"
    )
  }
  if (!lexical) value <- .oba_econ_dataframe(value, if (weather) prefix else "/input")
  if (!.oba_econ_object(value, lexical)) bad()
  times <- .oba_econ_array(.oba_ac_get(value, "timestamps", lexical), lexical)
  columns <- .oba_ac_get(value, "columns", lexical)
  if (is.null(times) || !.oba_econ_object(columns, lexical)) bad()
  for (key in .oba_ac_keys(columns, lexical)) {
    values <- .oba_econ_array(.oba_ac_get(columns, key, lexical), lexical)
    if (is.null(values) || length(values) != length(times)) bad()
  }
  if (!weather) {
    for (role in binding$roles) {
      if (!.oba_ac_has(columns, role, lexical)) {
        .oba_econ_error(
          "invalid_binding", "Mapped role column is absent",
          paste0("/economizerBinding/sourceRoleColumns/", role)
        )
      }
    }
    if (.oba_ac_has(value, "equipment_ids", lexical)) {
      ids <- .oba_econ_array(.oba_ac_get(value, "equipment_ids", lexical), lexical)
      if (is.null(ids) || length(ids) != length(times)) bad()
      if (any(!vapply(ids, .oba_econ_equal, FALSE,
                expected = binding$equipment, lexical = lexical
              ))) {
        .oba_econ_error(
          "invalid_binding", "Equipment identity differs",
          "/economizerBinding/equipmentId"
        )
      }
    }
  }
  ticks <- vector("list", length(times))
  for (i in seq_along(times)) {
    path <- paste0(prefix, "/timestamps/", i - 1L)
    ticks[[i]] <- .oba_econ_tick(times[[i]], path, lexical)
    if (!weather && i > 1L && .oba_source_big_cmp(ticks[[i]], ticks[[i - 1L]]) <= 0) {
      .oba_econ_error("invalid_timestamp", "History clock must strictly increase", path)
    }
  }
  roles <- if (weather) {
    c("weather_service_air_temperature", "weather_service_air_dew_point_temperature")
  } else {
    definition$roles
  }
  admitted <- stats::setNames(lapply(roles, function(role) {
    include <- .oba_ac_has(columns, role, lexical) && (weather || role %in% binding$roles)
    if (!include) {
      return(rep(NA_real_, length(times)))
    }
    values <- .oba_econ_array(.oba_ac_get(columns, role, lexical), lexical)
    vapply(values, .oba_econ_cell, NA_real_, lexical = lexical)
  }), roles)
  result <- list(ticks = ticks, columns = admitted)
  if (!weather) result$intervals <- .oba_source_intervals(ticks)
  result
}
