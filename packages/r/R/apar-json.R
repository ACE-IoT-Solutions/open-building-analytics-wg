.oba_apar_json <- function(value) {
  if (is.null(value)) {
    return("null")
  }
  if (is.list(value)) {
    parts <- vapply(value, .oba_apar_json, "")
    object <- identical(attr(value, "oba_json_kind"), "object") || !is.null(names(value))
    if (!object) {
      return(paste0("[", paste(parts, collapse = ","), "]"))
    }
    keys <- vapply(names(value), function(key) {
      as.character(jsonlite::toJSON(key,
        auto_unbox = TRUE
      ))
    }, "")
    return(paste0("{", paste(paste0(keys, ":", parts), collapse = ","), "}"))
  }
  if (length(value) != 1L || is.object(value)) {
    stop("APAR JSON requires explicit scalar/array kinds")
  }
  if (is.logical(value)) {
    return(if (is.na(value)) "null" else if (value) "true" else "false")
  }
  if (is.character(value)) {
    return(if (is.na(value)) "null" else as.character(jsonlite::toJSON(value, auto_unbox = TRUE)))
  }
  if (!is.numeric(value) || is.complex(value) || is.nan(value) || is.infinite(value)) {
    stop("unrepresentable APAR JSON output")
  }
  if (is.na(value)) {
    return("null")
  }
  if (value == 0 && 1 / value < 0) {
    return("-0.0")
  }
  trimws(formatC(value, digits = 17L, format = "g", decimal.mark = "."))
}

.oba_apar_write_json <- function(result, path) {
  if (.oba_apar_output_exists(path)) {
    .oba_apar_error("output_exists", "/out", "refusing to replace an existing APAR result")
  }
  text <- .oba_apar_json(.oba_apar_wire_fields(result))
  writeLines(text, path, useBytes = TRUE)
  invisible(path)
}

.oba_apar_output_exists <- function(path) {
  if (file.exists(path)) {
    return(TRUE)
  }
  link <- Sys.readlink(path)
  !is.na(link) && nzchar(link)
}
