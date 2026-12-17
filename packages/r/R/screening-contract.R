# Private six-screen batch; no public capability is admitted by these helpers.
.oba_s6_error <- function(code, message, path = "", sqlstate = NULL) {
  stop(structure(
    list(
      message = message, call = NULL, code = code, path = path,
      sourceSqlState = sqlstate,
      classification = if (identical(sqlstate, "22003")) {
        "source_arithmetic_overflow"
      } else {
        NULL
      }
    ),
    class = c("oba_screening_error", "error", "condition")
  ))
}

.oba_s6_pointer <- function(prefix, key) {
  paste0(prefix, "/", gsub("/", "~1", gsub("~", "~0", key, fixed = TRUE), fixed = TRUE))
}

.oba_s6_definition <- function(rule_id, root = NULL) {
  names <- c("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1")
  if (
    !is.character(rule_id) || length(rule_id) != 1 || is.na(rule_id) ||
      !rule_id %in% paste0("openfdd.", names)
  ) {
    .oba_s6_error("unknown_rule", "Unknown fixed source-screening rule", "/ruleId")
  }
  folder <- if (is.null(root)) {
    system.file("source-screening", package = "openbuildinganalytics", mustWork = TRUE)
  } else {
    file.path(root, "packages/r/inst/source-screening")
  }
  manifest_path <- file.path(folder, "manifest.json")
  pin <- "30ebd6ca1b813d60410eb6ab8089d37ee5bd272dd3bb10c4c89613c0bf0b5ad7"
  if (!identical(digest::digest(file = manifest_path, algo = "sha256"), pin)) {
    .oba_s6_error("invalid_profile_binding", "Packaged screening manifest differs")
  }
  manifest <- jsonlite::fromJSON(manifest_path, simplifyVector = FALSE)
  record <- Filter(function(x) identical(x$ruleId, rule_id), manifest$bindings)[[1]]
  path <- file.path(folder, record$file)
  if (!identical(digest::digest(file = path, algo = "sha256"), record$sha256)) {
    .oba_s6_error("invalid_profile_binding", "Packaged screening metadata differs")
  }
  jsonlite::fromJSON(path, simplifyVector = FALSE)
}

.oba_s6_mapping <- function(value) {
  if (!is.list(value)) {
    return(FALSE)
  }
  if (!length(value)) {
    return(TRUE)
  }
  !is.null(names(value)) && !anyNA(names(value)) &&
    all(nzchar(names(value))) && !anyDuplicated(names(value))
}

.oba_s6_nonempty <- function(value) {
  if (!is.character(value) || length(value) != 1 || is.na(value)) {
    return(FALSE)
  }
  # CPython's str.strip whitespace, pinned by the original source's runtime.
  whitespace <- c(9:13, 28:32, 133, 160, 5760, 8192:8202, 8232, 8233, 8239, 8287, 12288)
  points <- tryCatch(utf8ToInt(value), error = function(e) NA_integer_)
  !anyNA(points) && any(!points %in% whitespace)
}

.oba_s6_parameters <- function(definition, overrides) {
  if (is.null(overrides)) overrides <- list()
  if (!.oba_s6_mapping(overrides)) {
    .oba_s6_error("invalid_parameter", "Expected a parameter mapping", "/params")
  }
  declared <- vapply(definition$parameters, function(x) x$name, "")
  for (key in names(overrides)) {
    if (!key %in% declared) {
      .oba_s6_error(
        "invalid_parameter", "Unknown canonical parameter",
        .oba_s6_pointer("/params", key)
      )
    }
  }
  selected <- list()
  for (entry in definition$parameters) {
    key <- entry$name
    value <- if (key %in% names(overrides)) overrides[[key]] else entry$default
    if (
      !is.numeric(value) || is.logical(value) || length(value) != 1 ||
        !is.finite(value)
    ) {
      .oba_s6_error(
        "invalid_parameter", "Expected a finite numeric binary64 value",
        paste0("/params/", key)
      )
    }
    if (value < entry$min || value > entry$max) {
      .oba_s6_error(
        "invalid_parameter", "Parameter is outside declared bounds",
        paste0("/params/", key)
      )
    }
    selected[[key]] <- as.double(value)
  }
  minutes <- selected$confirmationSeconds / 60
  effective <- minutes * 60
  if (
    (selected$confirmationSeconds != 0 && minutes == 0) ||
      !is.finite(minutes) || !is.finite(effective)
  ) {
    .oba_s6_error(
      "invalid_parameter", "Wire conversion/bounds refusal",
      "/params/confirmationSeconds"
    )
  }
  list(
    values = selected, confirmation = .oba_source_literal(effective)$numeric,
    startup_rows = max(1, ceiling(600 / selected$pollSeconds))
  )
}

.oba_s6_binding <- function(definition, value) {
  fields <- c("equipmentId", "sourceRoleColumns", "resolvedProofProvenance")
  if (!.oba_s6_mapping(value) || !setequal(names(value), fields)) {
    .oba_s6_error(
      "invalid_binding", "Expected the exact explicit screening binding",
      "/screeningBinding"
    )
  }
  for (key in c("equipmentId", "resolvedProofProvenance")) {
    text <- value[[key]]
    if (!.oba_s6_nonempty(text)) {
      .oba_s6_error(
        "invalid_binding", "Expected a nonempty explicit binding",
        paste0("/screeningBinding/", key)
      )
    }
  }
  required <- vapply(definition$roles$required, function(x) x$name, "")
  optional <- vapply(definition$roles$optional, function(x) x$name, "")
  mapping <- value$sourceRoleColumns
  valid <- .oba_s6_mapping(mapping) && all(required %in% names(mapping)) &&
    all(names(mapping) %in% c(required, optional))
  if (valid) {
    valid <- all(vapply(names(mapping), function(key) identical(mapping[[key]], key), FALSE))
  }
  if (!valid) {
    .oba_s6_error(
      "invalid_binding", "Required roles need distinct declared identity bindings",
      "/screeningBinding/sourceRoleColumns"
    )
  }
  value
}
