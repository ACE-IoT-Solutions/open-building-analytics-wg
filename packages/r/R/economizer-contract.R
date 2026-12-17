# Resource copies are metadata only; no generated numerical rule bodies.
.oba_econ_definition <- function(rule_id) {
  index <- match(rule_id, .oba_econ_ids())
  if (is.na(index)) .oba_econ_error("unknown_rule", "Unknown economizer rule", "/ruleId")
  folder <- system.file("economizer", package = "openbuildinganalytics")
  if (!nzchar(folder) || !dir.exists(folder)) {
    .oba_econ_error("invalid_configuration", "Missing own economizer resources", "/card")
  }
  manifest <- file.path(folder, "manifest.json")
  if (!file.exists(manifest) || !identical(
    digest::digest(file = manifest, algo = "sha256"),
    "17939f06555d5d6fc1497ae1802c8837abbf7b418ef30faf5a819319b4206c9f"
  )) {
    .oba_econ_error("invalid_configuration", "Economizer resource manifest differs", "/card")
  }
  pins <- jsonlite::fromJSON(manifest, simplifyVector = FALSE)$files
  for (name in names(pins)) {
    if (!file.exists(file.path(folder, name)) ||
      !identical(
        digest::digest(file = file.path(folder, name), algo = "sha256"), pins[[name]]
      )) {
      .oba_econ_error("invalid_configuration", "Economizer resource bytes differ", "/card")
    }
  }
  registry <- jsonlite::fromJSON(file.path(folder, "registry.json"), simplifyVector = FALSE)
  config <- jsonlite::fromJSON(file.path(folder, "config.json"), simplifyVector = FALSE)[[rule_id]]
  list(
    number = index, metadata = registry$rules[[index]], config = config,
    roles = unique(c(unlist(config$required), unlist(config$optional)))
  )
}

.oba_econ_metadata_get <- function(value, key) {
  if (typeof(value) != "list") {
    return(NULL)
  }
  value[[key, exact = TRUE]]
}

.oba_econ_admission <- function(rule_id, card = NULL) {
  if (typeof(rule_id) != "character" || !is.null(attributes(rule_id)) ||
        length(rule_id) != 1L || is.na(rule_id) || !rule_id %in% .oba_econ_ids()) {
    .oba_econ_error("unknown_rule", "Unknown economizer rule", "/ruleId")
  }
  if (is.null(card)) card <- oba_describe(rule_id)
  capability <- .oba_econ_metadata_get(.oba_econ_metadata_get(card, "implementations"), "r")
  status <- .oba_econ_metadata_get(capability, "status")
  if (typeof(status) != "character" || length(status) != 1L || is.na(status) ||
        !is.null(attributes(status)) || !status %in% c("implemented", "verified")) {
    .oba_econ_error("not_implemented", "Native R economizer is unavailable", "/ruleId")
  }
  definition <- .oba_econ_definition(rule_id)
  expected <- list(
    id = rule_id, family = "openfdd", specVersion = "0.4.0",
    pipeline = list(economizerScreening = list(
      profileId = .oba_econ_profile(),
      sourceId = paste0("ECON-", definition$number), pollSecondsParameter = "pollSeconds"
    )),
    roles = definition$metadata$roles, parameters = definition$metadata$parameters
  )
  for (key in names(expected)) {
    if (!.oba_s6_metadata_equal(card[[key, exact = TRUE]], expected[[key]])) {
      .oba_econ_error(
        "invalid_configuration", "Card differs from fixed profile", paste0("/card/", key)
      )
    }
  }
  logic <- .oba_econ_metadata_get(card, "logic")
  if (!identical(.oba_econ_metadata_get(logic, "kind"), "procedural") ||
    !.oba_s6_metadata_equal(
      .oba_econ_metadata_get(logic, "steps"), definition$metadata$steps
    )) {
    .oba_econ_error("invalid_configuration", "Card procedure differs", "/card/logic")
  }
  if (!identical(
    .oba_econ_metadata_get(capability, "path"),
    paste0("packages/r/R/econ-", definition$number, ".R")
  ) ||
    !identical(.oba_econ_metadata_get(capability, "expressible"), TRUE) ||
    !"reason" %in% names(capability) || !is.null(.oba_econ_metadata_get(capability, "reason"))) {
    .oba_econ_error("invalid_configuration", "Native per-rule R capability differs", "/card")
  }
  invisible(definition)
}

.oba_econ_available_rules <- function() {
  .oba_econ_ids()[vapply(.oba_econ_ids(), function(id) {
    tryCatch(
      {
        .oba_econ_admission(id)
        TRUE
      },
      oba_economizer_error = function(e) FALSE
    )
  }, FALSE)]
}

.oba_econ_generic <- function(rule_id) {
  .oba_econ_admission(rule_id)
  .oba_econ_error("batch_only", "Use the exact economizer batch API", "/ruleId")
}
