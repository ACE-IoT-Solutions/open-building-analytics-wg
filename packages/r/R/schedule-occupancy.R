# Native scalar transport for the pinned source's fdd.try_double branch.
# No locale mutation, foreign library callback or equipment-state calculation.
.oba_sched_try_double <- function(value) {
  points <- .oba_ac_points(value, TRUE)
  if (is.null(points) || any(points == 0L | points > 127L)) {
    return(NULL)
  }
  content <- which(!points %in% c(9:13, 32L))
  if (!length(content)) {
    return(NULL)
  }
  points <- points[seq.int(content[1L], tail(content, 1L))]
  token <- intToUtf8(points)
  lower <- chartr("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", token)
  if (grepl("\\A[+-]?nan(?:\\([a-z0-9_]*\\))?\\z", lower, perl = TRUE)) {
    return(NaN)
  }
  if (grepl("\\A[+-]?(?:inf|infinity)\\z", lower, perl = TRUE)) {
    return(if (startsWith(lower, "-")) -Inf else Inf)
  }
  decimal <- "[+-]?(?:[0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
  hexadecimal <- paste0("[+-]?0[xX](?:[0-9a-fA-F]+(?:\\.[0-9a-fA-F]*)?|\\.[0-9a-fA-F]+)",
                        "(?:[pP][+-]?[0-9]+)?")
  hex <- grepl(paste0("\\A", hexadecimal, "\\z"), token, perl = TRUE)
  if (!hex && !grepl(paste0("\\A", decimal, "\\z"), token, perl = TRUE)) {
    return(NULL)
  }
  mantissa <- sub(if (hex) "[pP].*" else "[eE].*", "", token)
  if (hex) mantissa <- sub("\\A[+-]?0[xX]", "", mantissa, perl = TRUE)
  nonzero <- grepl(if (hex) "[1-9a-fA-F]" else "[1-9]", mantissa)
  if (!nonzero) {
    return(if (startsWith(token, "-")) -0 else 0)
  }
  number <- suppressWarnings(as.double(token))
  if (is.na(number)) {
    # A grammar-valid scalar unsupported by this host parser cannot become NULL/healthy.
    .oba_source_error("unsupported_source_scalar", "Native host cannot decode this source scalar")
  }
  if (is.infinite(number) || number == 0) {
    return(NULL)
  }
  number
}

.oba_sched_unoccupied <- function(value) {
  points <- .oba_ac_points(value, TRUE)
  content <- which(points != 32L)
  trimmed <- if (length(content)) points[seq.int(content[1L], tail(content, 1L))] else integer()
  # Recognized names contain ASCII only; non-ASCII codepoints are never normalized.
  folded <- trimmed
  upper <- folded >= 65L & folded <= 90L
  folded[upper] <- folded[upper] + 32L
  text <- .oba_ac_string(folded)
  labels <- c("unoccupied", "unocc", "off", "false", "night", "standby", "setback", "no")
  if (any(vapply(labels, function(label) .oba_ac_equal(text, label), FALSE))) {
    return(TRUE)
  }
  number <- .oba_sched_try_double(.oba_ac_string(trimmed))
  !is.null(number) && !is.nan(number) && number <= 0.05
}
