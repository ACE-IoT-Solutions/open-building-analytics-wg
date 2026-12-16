.oba_apar_json_kinds <- function(value) {
  if (!is.list(value)) return(value)
  kind <- if (is.null(names(value))) "array" else "object"
  for (i in seq_along(value)) value[i] <- list(.oba_apar_json_kinds(value[[i]]))
  attr(value, "oba_json_kind") <- kind
  value
}

.oba_apar_read_json <- function(path) {
  # parse_json keeps JSON objects named, including an empty named object. Tag
  # arrays before native validation so [] cannot become an empty parameter object.
  value <- jsonlite::parse_json(paste(readLines(path, warn = FALSE, encoding = "UTF-8"),
    collapse = "\n"), simplifyVector = FALSE)
  .oba_apar_json_kinds(value)
}
