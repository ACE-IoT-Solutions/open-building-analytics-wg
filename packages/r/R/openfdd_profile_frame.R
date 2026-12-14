.oba_source_csv <- function(path) {
  bytes <- readBin(path, "raw", n = file.info(path)$size)
  if (
    any(bytes == as.raw(0)) || is.na(
      iconv(
        rawToChar(bytes),
        from = "UTF-8",
        to = "UTF-8",
        sub = NA

      )
    )
  ) {
    .oba_source_error("invalid_csv", "CSV must be valid UTF-8 without NUL bytes")
  }
  widths <- tryCatch(
    utils::count.fields(path, sep = ",", quote = "\"", comment.char = "", blank.lines.skip = FALSE),
    error = function(error) .oba_source_error("invalid_csv", "Malformed CSV records")
  )
  complete <- widths[!is.na(widths)]
  if (!length(complete) || is.na(utils::tail(widths, 1)) || any(complete != complete[1])) {
    .oba_source_error("invalid_csv", "Every CSV record must match the header width")
  }
  frame <- utils::read.csv(
    path,
    colClasses = "character",
    check.names = FALSE,
    stringsAsFactors = FALSE,
    na.strings = NULL,
    fill = FALSE,
    row.names = NULL,
    comment.char = "",
    blank.lines.skip = FALSE

  )
  if (anyDuplicated(names(frame)) || !"timestamp_utc" %in% names(frame)) {
    .oba_source_error("invalid_columns", "Unique headers and timestamp_utc required")
  }
  pattern <- "^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)([eE][+-]?[0-9]+)?$"
  for (name in setdiff(names(frame), c("timestamp_utc", "equipment_id"))) {
    tokens <- trimws(frame[[name]])
    good <- grepl(pattern, tokens) & !grepl("[^0-9eE+.-]", tokens)
    values <- rep(NA_real_, length(tokens))
    values[good] <- suppressWarnings(as.double(tokens[good]))
    values[!is.finite(values)] <- NA_real_
    frame[[name]] <- values
  }
  frame
}

.oba_source_cell <- function(value) {
  if (!is.numeric(value) || is.logical(value) || length(value) != 1 || !is.finite(value)) {
    return(NA_real_)
  }
  as.double(value)
}

.oba_source_frame <- function(profile, input) {
  if (!is.data.frame(input) || anyDuplicated(names(input))) {
    .oba_source_error(
      "invalid_input",
      "Expected a data.frame with unique column names",
      "/columns"

    )
  }
  for (name in unlist(profile$requiredColumns)) {
    if (!name %in% names(input)) {
      .oba_source_error(
        "missing_column",
        "Required source column absent",
        paste0(
          "/columns/",
          name

        )
      )
    }
  }
  if (!"timestamp_utc" %in% names(input)) {
    .oba_source_error(
      "missing_column",
      "Explicit timestamp_utc column required",
      "/columns/timestamp_utc"

    )
  }
  if ("equipment_id" %in% names(input) && length(unique(input$equipment_id)) > 1) {
    .oba_source_error(
      "invalid_input",
      "One equipment per source history",
      "/columns/equipment_id"
    )
  }
  ticks <- lapply(
    seq_len(nrow(input)),
    function(i) {
      tryCatch(
        .oba_source_clock(input$timestamp_utc[i]),
        oba_source_error = function(error) {
          .oba_source_error(
            if (error$code == "invalid_number") {
              "invalid_timestamp"
            } else {
              error$code
            },
            error$message,
            paste0("/rows/", i - 1, "/timestamp_utc")
          )
        }
      )
    }
  )
  intervals <- .oba_source_intervals(ticks)
  names <- c(unlist(profile$requiredColumns), unlist(profile$optionalColumns))
  values <- lapply(
    names,
    function(name) {
      cells <- if (name %in% colnames(input)) {
        input[[name]]
      } else {
        rep(NA_real_, nrow(input))
      }
      numbers <- vapply(
        seq_len(nrow(input)),
        function(i) .oba_source_cell(cells[[i]]),
        0

      )
      if (profile$operands[[paste0("wire.", name)]]$adapter == "multiply1000") {
        selected <- !is.na(numbers)
        numbers[selected] <- numbers[selected] * 1000
        if (any(!is.finite(numbers[selected]))) {
          .oba_source_error(
            "wire_conversion_overflow",
            "Flow conversion is not finite",
            paste0("/columns/", name)

          )
        }
      }
      numbers
    }
  )
  names(values) <- names
  list(ticks = ticks, values = values, holds = intervals$holds, gaps = intervals$gaps)
}
