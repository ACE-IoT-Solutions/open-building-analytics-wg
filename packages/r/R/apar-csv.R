.oba_apar_csv_records <- function(text) {
  characters <- strsplit(text, "", fixed = TRUE)[[1]]
  records <- list()
  fields <- character()
  cell <- ""
  quoted <- closed <- started <- FALSE
  i <- 1L
  while (i <= length(characters)) {
    character <- characters[i]
    if (quoted) {
      if (character == '"') {
        if (i < length(characters) && characters[i + 1L] == '"') {
          cell <- paste0(cell, '"')
          i <- i + 1L
        } else {
          quoted <- FALSE
          closed <- TRUE
        }
      } else {
        cell <- paste0(cell, character)
      }
    } else if (character == "," || character %in% c("\r", "\n")) {
      nonempty_record <- length(fields) > 0L || started || closed || nzchar(cell)
      fields <- c(fields, cell)
      cell <- ""
      closed <- started <- FALSE
      if (character != ",") {
        if (nonempty_record) records[[length(records) + 1L]] <- fields
        fields <- character()
        if (character == "\r" && i < length(characters) && characters[i + 1L] == "\n") i <- i + 1L
      }
    } else if (closed) {
      .oba_apar_error("invalid_input", "/csv", "unexpected characters after quoted field")
    } else if (character == '"') {
      if (started) .oba_apar_error("invalid_input", "/csv", "quote inside unquoted field")
      quoted <- started <- TRUE
    } else {
      cell <- paste0(cell, character)
      started <- TRUE
    }
    i <- i + 1L
  }
  if (quoted) .oba_apar_error("invalid_input", "/csv", "unclosed quoted field")
  if (length(fields) || started || closed || nzchar(cell)) {
    records[[length(records) + 1L]] <- c(fields, cell)
  }
  records
}

.oba_apar_csv_number <- function(value) {
  value <- trimws(value, whitespace = "[ \t\r\n]")
  if (!nzchar(value)) {
    return(NULL)
  }
  grammar <- "\\A[+-]?(?:[0-9]+(?:[.][0-9]*)?|[.][0-9]+)(?:[eE][+-]?[0-9]+)?\\z"
  if (grepl(grammar, value, perl = TRUE)) as.double(value) else value
}

.oba_apar_csv <- function(path) {
  bytes <- readBin(path, "raw", n = file.info(path)$size)
  records <- .oba_apar_csv_records(rawToChar(bytes))
  if (!length(records)) .oba_apar_error("invalid_input", "/csv", "missing CSV header")
  header <- records[[1]]
  if (!length(header) || header[1] != "timestamp_utc" ||
        anyDuplicated(header) || any(!nzchar(header))) {
    .oba_apar_error(
      "invalid_input", "/csv/header", "expected unique columns and timestamp_utc first"
    )
  }
  rows <- records[-1L]
  times <- vector("list", length(rows))
  columns <- stats::setNames(
    lapply(header[-1L], function(name) vector("list", length(rows))), header[-1L]
  )
  for (i in seq_along(rows)) {
    if (length(rows[[i]]) != length(header)) {
      .oba_apar_error(
        "invalid_input", paste0("/rows/", i - 1L), "CSV row width differs from header"
      )
    }
    times[[i]] <- rows[[i]][1]
    for (j in seq_along(columns)) {
      value <- rows[[i]][j + 1L]
      columns[[j]][i] <- list(
        if (header[j + 1L] == "equipment_id") value else .oba_apar_csv_number(value)
      )
    }
  }
  list(timestamps = times, columns = columns)
}
