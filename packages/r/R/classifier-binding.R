.oba_scalar <- function(value) {
  if (!is.numeric(value) || is.complex(value) || length(value) != 1L || !is.finite(value)) {
    NA_real_
  } else {
    as.double(value)
  }
}

.oba_vector <- function(value) {
  (is.atomic(value) || is.list(value)) && is.null(dim(value)) &&
    (!is.list(value) || is.null(names(value))) && !is.null(value)
}

.oba_pointer <- function(value) {
  gsub("/", "~1", gsub("~", "~0", value, fixed = TRUE), fixed = TRUE)
}

.oba_binding_error <- function(code, path) {
  stop(structure(list(message = code, code = code, path = path),
    class = c("oba_binding_error", "error", "condition")
  ))
}

.oba_binding <- function(value) {
  errors <- new.env(parent = emptyenv())
  errors$paths <- character()
  add <- function(path) errors$paths <- c(errors$paths, path)
  object <- function(x, path) {
    invalid <- !is.list(x) || (length(x) && is.null(names(x)))
    if (invalid || anyNA(names(x)) || anyDuplicated(names(x))) {
      add(path)
      return(list())
    }
    x
  }
  keys <- function(x, allowed, required, path) {
    for (key in union(setdiff(names(x), allowed), setdiff(required, names(x)))) {
      add(paste0(path, "/", .oba_pointer(key)))
    }
  }
  string <- function(x, path) {
    if (!is.character(x) || length(x) != 1L || is.na(x) || !nzchar(x)) {
      add(path)
      return(NULL)
    }
    x
  }
  number <- function(x, path, percent = FALSE) {
    result <- .oba_scalar(x)
    if (is.na(result) || (percent && (result < 0 || result > 100))) add(path)
    result
  }
  coil <- function(x, path) {
    x <- object(x, path)
    keys(x, c("installed", "commandColumn"), "installed", path)
    if (identical(x$installed, FALSE)) {
      if ("commandColumn" %in% names(x)) add(paste0(path, "/commandColumn"))
      return(NULL)
    }
    if (!identical(x$installed, TRUE)) {
      add(paste0(path, "/installed"))
      return(NULL)
    }
    string(x$commandColumn, paste0(path, "/commandColumn"))
  }
  endpoint <- function(x, path) {
    x <- object(x, path)
    if (identical(names(x), "constantPercent")) {
      return(list(constant = number(x$constantPercent, paste0(path, "/constantPercent"), TRUE)))
    }
    if (identical(names(x), "column")) {
      return(list(column = string(x$column, paste0(path, "/column"))))
    }
    add(path)
    list()
  }
  item <- object(value, "")
  common <- c("contractVersion", "mode", "fanProof")
  derived <- c("topology", "heatingCoil", "coolingCoil", "damperColumn")
  endpoints <- c("maxReturnAirPosition", "minimumOutdoorAirPosition")
  mode <- item$mode
  topology <- item$topology
  selected <- character()
  if (identical(mode, "supplied")) {
    allowed <- required <- c(common, "stateColumn")
  } else if (identical(mode, "derived")) {
    known <- is.character(topology) && length(topology) == 1L && !is.na(topology) &&
      topology %in% c("return_fan", "relief_common", "relief_separate_minimum")
    if (known) {
      selected <- switch(topology,
        return_fan = "maxReturnAirPosition",
        relief_common = "minimumOutdoorAirPosition",
        character()
      )
    }
    allowed <- c(common, derived, if (known) selected else endpoints)
    required <- c(common, derived, selected)
  } else {
    allowed <- c(common, derived, endpoints, "stateColumn")
    required <- common
    add("/mode")
  }
  keys(item, allowed, required, "")
  if (!identical(item$contractVersion, "g36-mzvav-state-1")) add("/contractVersion")
  proof <- object(item$fanProof, "/fanProof")
  keys(proof, c("source", "column", "threshold"), c("source", "column", "threshold"), "/fanProof")
  source <- proof$source
  if (!identical(source, "status") && !identical(source, "command")) add("/fanProof/source")
  proof_column <- string(proof$column, "/fanProof/column")
  threshold <- number(proof$threshold, "/fanProof/threshold", identical(source, "command"))
  state <- heat <- cool <- damper <- bound_endpoint <- NULL
  if (identical(mode, "supplied")) state <- string(item$stateColumn, "/stateColumn")
  if (identical(mode, "derived")) {
    if (!known) add("/topology")
    heat <- coil(item$heatingCoil, "/heatingCoil")
    cool <- coil(item$coolingCoil, "/coolingCoil")
    damper <- string(item$damperColumn, "/damperColumn")
    if (identical(topology, "return_fan")) {
      bound_endpoint <- endpoint(item$maxReturnAirPosition, "/maxReturnAirPosition")
    } else if (identical(topology, "relief_common")) {
      bound_endpoint <- endpoint(item$minimumOutdoorAirPosition, "/minimumOutdoorAirPosition")
    }
  }
  if (length(errors$paths)) {
    first <- sort(unique(errors$paths), method = "radix")[1L]
    .oba_binding_error("invalid_configuration", first)
  }
  columns <- unique(c(proof_column, state, heat, cool, damper, bound_endpoint$column))
  list(
    mode = mode, topology = topology, proof = proof_column, source = source,
    threshold = threshold, state = state, heat = heat, cool = cool, damper = damper,
    endpoint = bound_endpoint, columns = columns
  )
}
