#' List native rule identifiers
#' @importFrom data.table as.data.table copy set
#' @return Native kernel identifiers. Execution also requires the packaged card's
#'   R capability status to be implemented or verified; staged metadata can refuse a kernel.
#' @export
oba_rules <- function() {
  c(
    sprintf("g36.mzvav.fc%02d", 1:15), "oba.sensor.flatline",
    vapply(.oba_source_registry()$rules, `[[`, "", "cardId"), .oba_apar_available_rules(),
    .oba_vp_available_rules(), .oba_ac_available_rules(), .oba_s6_available_rules(),
    .oba_econ_available_rules(), .oba_sr_available()
  )
}

#' List catalog identifiers, including definitions without native kernels
#' @return A character vector of all packaged card identifiers.
#'   Use [oba_rules()] for native kernels.
#' @export
oba_catalog <- function() {
  paths <- list.files(system.file("cards", package = "openbuildinganalytics"),
    pattern = "[.]json$", full.names = TRUE
  )
  sort(vapply(paths, function(path) {
    jsonlite::fromJSON(path, simplifyVector = FALSE)$id
  }, ""), method = "radix")
}

#' Describe a catalog rule
#' @param rule_id A value returned by [oba_catalog()].
#' @return The packaged rule card as a named list, including honest capability gaps.
#' @export
oba_describe <- function(rule_id) {
  if (length(rule_id) != 1L || is.na(rule_id) || !rule_id %in% oba_catalog()) {
    stop("unsupported rule_id", call. = FALSE)
  }
  path <- system.file("cards", paste0(rule_id, ".json"),
    package = "openbuildinganalytics", mustWork = TRUE
  )
  jsonlite::fromJSON(path, simplifyVector = FALSE)
}

.oba_r_admitted <- function(card) {
  status <- card[["implementations", exact = TRUE]][["r", exact = TRUE]][["status", exact = TRUE]]
  is.character(status) && length(status) == 1L && !is.na(status) &&
    status %in% c("implemented", "verified")
}

.oba_params <- function(card, overrides) {
  named <- !length(overrides) || (!is.null(names(overrides)) && !anyDuplicated(names(overrides)))
  if (!is.list(overrides) || !named) {
    stop("params must be a uniquely named list", call. = FALSE)
  }
  defs <- card$parameters
  names(defs) <- vapply(defs, `[[`, "", "name")
  if (length(setdiff(names(overrides), names(defs)))) {
    stop("unknown parameter", call. = FALSE)
  }
  lapply(defs, function(def) {
    x <- if (def$name %in% names(overrides)) overrides[[def$name]] else def$default
    valid <- is.numeric(x) && !is.complex(x) && length(x) == 1L && is.finite(x) &&
      x >= def$min && x <= def$max
    if (!valid) stop(paste("invalid parameter", def$name), call. = FALSE)
    as.double(x)
  })
}

#' Evaluate one equipment's UTC observations
#' @param rule_id A value returned by [oba_rules()].
#' @param data A data frame (including a tibble or data.table) with a UTC POSIXct
#'   timestamp_utc column and numeric columns named by required card roles. Source
#'   profiles additionally accept complete UTC ISO strings or unique binary64 microticks.
#' @param params Named list of numeric parameter overrides, in card SI units.
#' @param streaming FALSE for this batch API. Source profiles reject TRUE with a typed error.
#' @param apar_binding Explicit qualified APAR binding; ignored by other families.
#' @param screening_binding Explicit fixed source-screening binding; ignored by other families.
#' @return A data frame with timestamp_utc, raw and confirmed logical columns.
#'   Unknown values are NA. Attributes summary, diagnostics and timeline contain
#'   the assessment, original-row operands and expanded control-event timeline.
#'   Source profiles retain the original UTC clock column and expose profileId and
#'   nullable sourceSummary attributes. Use [oba_run_with_diagnostics()] for their
#'   actual wire operands and typed sourceExecution capture.
#'   The six source-screening rules return empty diagnostics and no sourceExecution;
#'   [oba_run_screening()] returns their exact five-field result directly.
#'   APAR additionally accepts explicit raw numeric or original UTC-text clocks;
#'   it never implicitly converts POSIXct into its numerical clock domain.
#' @export
#' @examples
#' oba_rules()
#' oba_describe("g36.mzvav.fc01")$id
oba_run <- function(rule_id, data, params = list(), streaming = FALSE, apar_binding = NULL,
                    screening_binding = NULL) {
  if (rule_id %in% .oba_econ_ids()) .oba_econ_generic(rule_id)
  if (rule_id %in% .oba_sr_ids()) .oba_sr_generic(rule_id)
  if (rule_id %in% .oba_sr_ids(FALSE)) .oba_sr_generic(rule_id, FALSE)
  card <- oba_describe(rule_id)
  if (rule_id %in% .oba_s6_ids()) {
    return(.oba_s6_public_frame(card, data, params, streaming, screening_binding))
  }
  if (!is.null(card$pipeline$aircx)) .oba_ac_generic(rule_id)
  if (!is.null(card$pipeline$vpacc)) .oba_vp_generic(rule_id)
  if (!is.null(card$pipeline$apar)) {
    return(.oba_apar_public(rule_id, data, params, streaming, apar_binding))
  }
  if (!is.null(card$pipeline$profile)) {
    return(.oba_source_public(card, data, params, streaming, FALSE))
  }
  if (!identical(streaming, FALSE)) stop("oba_run is a batch API", call. = FALSE)
  if (!rule_id %in% oba_rules() || !.oba_r_admitted(card)) {
    stop(structure(
      list(message = paste("not_implemented: no native R kernel for", rule_id), call = NULL),
      class = c("oba_not_implemented", "error", "condition")
    ))
  }
  p <- .oba_params(card, params)
  if (!is.data.frame(data) || anyDuplicated(names(data))) {
    stop("data must be a data frame with unique column names", call. = FALSE)
  }
  ts <- data$timestamp_utc
  valid_time <- inherits(ts, "POSIXct") && identical(attr(ts, "tzone"), "UTC") &&
    all(is.finite(as.numeric(ts))) && all(diff(as.numeric(ts)) > 0)
  if (!valid_time) {
    stop("timestamp_utc must be strictly increasing finite UTC POSIXct", call. = FALSE)
  }
  required <- vapply(card$roles$required, `[[`, "", "name")
  if (length(setdiff(required, names(data)))) {
    stop("missing required role columns", call. = FALSE)
  }
  selected <- as.data.frame(data)[, c("timestamp_utc", required), drop = FALSE]
  frame <- data.table::copy(data.table::as.data.table(selected))
  for (def in card$roles$required) {
    x <- frame[[def$name]]
    if (!is.numeric(x) || is.complex(x)) x <- rep(NA_real_, nrow(frame))
    x[!is.finite(x)] <- NA_real_
    if (!is.null(def$allowedValues)) x[!x %in% unlist(def$allowedValues)] <- NA_real_
    data.table::set(frame, j = def$name, value = as.double(x))
  }
  if (is.null(card$pipeline$smoothing$windows)) {
    .oba_fold(rule_id, frame, card, p)
  } else {
    config <- .oba_independent_config(card, p)
    kernel <- .oba_compile_kernel(rule_id, required, p)
    .oba_stage_fold(frame, config, kernel)
  }
}
