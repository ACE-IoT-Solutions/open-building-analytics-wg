.oba_vp_csv_records <- function(text) {
  chars <- strsplit(text, "", fixed = TRUE)[[1L]]
  state <- new.env(parent = emptyenv())
  state$rows <- list()
  state$fields <- character()
  state$field <- ""
  quoted <- state$closed <- state$started <- FALSE
  index <- 1L
  emit <- function() {
    if (state$started || state$closed || length(state$fields) || nzchar(state$field)) {
      state$rows[[length(state$rows) + 1L]] <- c(state$fields, state$field)
    }
    state$fields <- character()
    state$field <- ""
    state$closed <- state$started <- FALSE
  }
  while (index <= length(chars)) {
    current <- chars[index]
    if (quoted) {
      if (current == '"') {
        if (index < length(chars) && chars[index + 1L] == '"') {
          state$field <- paste0(state$field, '"')
          index <- index + 1L
        } else {
          quoted <- FALSE
          state$closed <- TRUE
        }
      } else {
        state$field <- paste0(state$field, current)
      }
    } else if (current == ",") {
      state$fields <- c(state$fields, state$field)
      state$field <- ""
      state$started <- state$closed <- FALSE
    } else if (current %in% c("\r", "\n")) {
      emit()
      if (current == "\r" && index < length(chars) && chars[index + 1L] == "\n") index <- index + 1L
    } else if (current == '"' && !state$started && !state$closed && !nzchar(state$field)) {
      quoted <- state$started <- TRUE
    } else {
      if (state$closed || current == '"') .oba_vp_error("invalid_configuration", "/frame")
      state$field <- paste0(state$field, current)
      state$started <- TRUE
    }
    index <- index + 1L
  }
  if (quoted) .oba_vp_error("invalid_configuration", "/frame")
  emit()
  state$rows
}

.oba_vp_csv_cell <- function(token) {
  if (!nzchar(token)) {
    return(NULL)
  }
  if (tolower(token) == "true") {
    return(TRUE)
  }
  if (tolower(token) == "false") {
    return(FALSE)
  }
  numeric <- grepl("^[+-]?([0-9]+(\\.[0-9]*)?|\\.[0-9]+)([eE][+-]?[0-9]+)?\\z", token, perl = TRUE)
  if (!numeric) {
    return(token)
  }
  number <- suppressWarnings(as.double(token))
  if (!is.finite(number)) {
    return(NULL)
  }
  if (number == 0 && startsWith(token, "-")) number <- -abs(number)
  number
}

.oba_vp_csv <- function(path) {
  text <- rawToChar(readBin(path, "raw", n = file.info(path)$size))
  records <- .oba_vp_csv_records(text)
  if (!length(records)) .oba_vp_error("missing_column", "/frame/columns")
  headers <- records[[1L]]
  if (anyDuplicated(headers)) .oba_vp_error("missing_column", "/frame/columns")
  if (!"timestamp_utc" %in% headers) .oba_vp_error("missing_column", "/frame/timestamps")
  if (!"equipment_id" %in% headers) .oba_vp_error("missing_column", "/frame/equipment_ids")
  records <- records[-1L]
  count <- length(records)
  times <- identities <- vector("list", count)
  names <- setdiff(headers, c("timestamp_utc", "equipment_id"))
  columns <- stats::setNames(lapply(names, function(name) vector("list", count)), names)
  for (i in seq_along(records)) {
    row <- records[[i]]
    if (length(row) != length(headers)) .oba_vp_error("invalid_configuration", "/frame")
    names(row) <- headers
    times[[i]] <- .oba_vp_get(row, "timestamp_utc")
    identities[[i]] <- .oba_vp_get(row, "equipment_id")
    for (key in names) {
      column <- match(key, names(columns))
      columns[[column]][i] <- list(.oba_vp_csv_cell(.oba_vp_get(row, key)))
    }
  }
  list(
    timestamps = times, equipment_ids = identities,
    columns = structure(columns, class = "oba_vp_json_object")
  )
}
