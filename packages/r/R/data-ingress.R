.oba_csv_frame <- function(path) {
  frame <- utils::read.csv(path, check.names = FALSE, colClasses = "character", na.strings = "")
  if (!"timestamp_utc" %in% names(frame)) stop("CSV requires timestamp_utc")
  text <- frame$timestamp_utc
  utc <- paste0(
    "\\A[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T",
    "([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]([.][0-9]+)?(Z|[+]00:00)\\z"
  )
  if (anyNA(text) || any(!grepl(utc, text, perl = TRUE))) {
    stop("CSV timestamps must be complete UTC ISO timestamps")
  }
  frame$timestamp_utc <- as.POSIXct(sub("Z$", "+0000", sub("[+]00:00$", "+0000", text)),
    format = "%Y-%m-%dT%H:%M:%OS%z", tz = "UTC"
  )
  pattern <- "^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)([eE][+-]?[0-9]+)?$"
  for (name in setdiff(names(frame), "timestamp_utc")) {
    text <- trimws(frame[[name]])
    valid <- !is.na(text) & grepl(pattern, text)
    values <- rep(NA_real_, length(text))
    values[valid] <- suppressWarnings(as.numeric(text[valid]))
    values[!is.finite(values)] <- NA_real_
    frame[[name]] <- values
  }
  frame
}
