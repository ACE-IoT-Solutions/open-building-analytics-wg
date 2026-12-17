# CPython csv.reader defaults: excel dialect, strict=FALSE, limit=131072 characters.
# A record iterator preserves header-before-body and first malformed-row priority.
.oba_s6_wire_csv_reader <- function(bytes) {
  if (typeof(bytes) == "raw" && is.null(attributes(bytes))) {
    points <- .oba_ac_utf8_points(bytes)
  } else {
    points <- .oba_ac_points(bytes)
  }
  fail <- function(message) .oba_s6_wire_error("invalid_input", message, "/csv")
  if (is.null(points)) fail("Expected scalar-Unicode UTF8 CSV bytes or plain text")
  cursor <- 1L
  count <- length(points)
  read_record <- function() {
    if (cursor > count) return(NULL)
    state <- "record"
    fields <- list()
    buffer <- integer(256L)
    used <- 0L
    append <- function(point) {
      if (used >= 131072L) fail("CSV field exceeds the source 131072-character limit")
      used <<- used + 1L
      if (used > length(buffer)) length(buffer) <<- min(131072L, length(buffer) * 2L)
      buffer[used] <<- point
    }
    field <- function() {
      fields[[length(fields) + 1L]] <<- .oba_ac_string(head(buffer, used))
      used <<- 0L
    }
    while (cursor <= count) {
      point <- points[cursor]
      cursor <<- cursor + 1L
      if (state == "quoted") {
        if (point == 34L) state <- "after_quote" else append(point)
        next
      }
      if (state == "after_quote" && point == 34L) {
        append(34L)
        state <- "quoted"
        next
      }
      if (point %in% c(10L, 13L)) {
        if (state != "record") field()
        if (point == 13L && cursor <= count && points[cursor] == 10L) {
          cursor <<- cursor + 1L
        }
        return(fields)
      }
      if (point == 44L) {
        field()
        state <- "field"
      } else if (point == 34L && state %in% c("record", "field")) {
        state <- "quoted"
      } else {
        append(point)
        state <- "unquoted"
      }
    }
    # Default strict=FALSE accepts an unterminated quoted field at EOF.
    field()
    fields
  }
  list(read_record = read_record)
}

.oba_s6_wire_csv_number <- function(value) {
  points <- .oba_ac_points(value, TRUE)
  whitespace <- c(9:13, 28:32, 133, 160, 5760, 8192:8202, 8232, 8233, 8239, 8287, 12288)
  while (length(points) && points[1L] %in% whitespace) points <- points[-1L]
  while (length(points) && tail(points, 1L) %in% whitespace) points <- head(points, -1L)
  if (!length(points) || any(points == 0L | points > 127L)) return(NULL)
  token <- intToUtf8(points)
  pattern <- "\\A[+-]?(?:[0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(?:[eE][+-]?[0-9]+)?\\z"
  if (!grepl(pattern, token, perl = TRUE)) return(NULL)
  value <- structure(list(token = token), class = "oba_aircx_number")
  if (is.finite(.oba_ac_number(value, TRUE))) value else NULL
}

.oba_s6_wire_csv_input <- function(bytes) {
  reader <- .oba_s6_wire_csv_reader(bytes)
  header <- reader$read_record()
  valid <- length(header) > 0L && all(vapply(header, function(x) {
    length(.oba_ac_points(x, TRUE)) > 0L
  }, FALSE))
  if (valid) {
    for (i in seq_along(header)) {
      if (i > 1L && any(vapply(header[seq_len(i - 1L)], function(key) {
        .oba_ac_equal(header[[i]], key)
      }, FALSE))) valid <- FALSE
    }
  }
  stamp_index <- which(vapply(header, function(key) .oba_ac_equal(key, "timestamp_utc"), FALSE))
  if (!valid || length(stamp_index) != 1L) {
    .oba_s6_wire_error(
      "invalid_input", "Expected unique nonempty CSV headers and timestamp_utc", "/columns"
    )
  }
  keys <- header[-stamp_index]
  columns <- lapply(keys, function(key) list())
  stamps <- list()
  row <- 0L
  repeat {
    record <- reader$read_record()
    if (is.null(record)) break
    if (length(record) != length(header)) {
      .oba_s6_wire_error(
        "invalid_input", "CSV row width differs from header", paste0("/rows/", row)
      )
    }
    row <- row + 1L
    stamps[[row]] <- .oba_ac_map(
      lapply(c("kind", "value"), function(x) .oba_ac_string(utf8ToInt(x))),
      list(.oba_ac_string(utf8ToInt("Utc")), record[[stamp_index]])
    )
    cells <- record[-stamp_index]
    for (i in seq_along(keys)) {
      value <- if (.oba_ac_equal(keys[[i]], "equipment_id")) {
        cells[[i]]
      } else .oba_s6_wire_csv_number(cells[[i]])
      columns[[i]][row] <- list(value)
    }
  }
  .oba_ac_map(
    lapply(c("timestamps", "columns"), function(x) .oba_ac_string(utf8ToInt(x))),
    list(structure(stamps, class = "oba_aircx_array"), .oba_ac_map(
      keys, lapply(columns, function(x) structure(x, class = "oba_aircx_array"))
    ))
  )
}
