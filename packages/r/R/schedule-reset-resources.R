# Own immutable metadata only: no expression AST or generated scientific body.
.oba_sr_ids <- function(schedule = TRUE) {
  paste0("openfdd.", if (schedule) {
    c("sched-1", "sched-247", "sched-motor-offhrs", "short-cycle")
  } else {
    c("reset-1", "trim-1")
  })
}

.oba_sr_sources <- function(schedule = TRUE) {
  if (schedule) {
    c("SCHED-1", "SCHED-247", "SCHED-MOTOR-OFFHRS", "SHORT-CYCLE")
  } else {
    c("RESET-1", "TRIM-1")
  }
}

.oba_sr_profile <- function(schedule = TRUE) {
  if (schedule) {
    "openfdd-schedule-runtime-pg17.12-source-v1"
  } else {
    "openfdd-reset-trim-pg17.12-fixed-v1"
  }
}

.oba_sr_error <- function(code, path, schedule = TRUE, rule = NULL, message = "") {
  if (schedule && !nzchar(message)) {
    message <- switch(code,
      unknown_rule = "Unknown schedule/runtime rule.",
      not_implemented = "Native R implementation is unavailable.",
      invalid_configuration = "Native card binding is inconsistent.",
      batch_only = "This source profile is retrospective batch logic.",
      source_execution = "Source execution failed.",
      "Native source-profile admission failed."
    )
  }
  stop(structure(list(
    message = message, call = NULL, code = code, path = path,
    schedule = schedule, rule = rule
  ), class = c(
    "oba_schedule_reset_error",
    if (code == "not_implemented") "oba_not_implemented", "error", "condition"
  )))
}

.oba_sr_envelope <- function(error) {
  value <- unclass(error)
  if (!value$schedule) {
    fields <- list(code = value$code, path = value$path)
    if (value$code == "source_execution_error") fields$sqlstate <- "22003"
    return(list(error = fields))
  }
  list(
    profile = .oba_sr_profile(), ruleId = value$rule,
    error = list(kind = value$code, path = value$path, message = value$message)
  )
}

.oba_sr_resources <- function(fail) {
  folder <- system.file("schedule-reset", "_generated", package = "openbuildinganalytics")
  manifest <- file.path(folder, "manifest.json")
  if (!nzchar(folder) || !file.exists(manifest) ||
    !identical(
      digest::digest(file = manifest, algo = "sha256"),
      "e83a2b7b5e9b83620b115c3e8564b79e54f776c4f42ce1cd947360bdf999172c"
    )) {
    fail("invalid_configuration", "/card")
  }
  pins <- jsonlite::fromJSON(manifest, simplifyVector = FALSE)$files
  for (name in names(pins)) {
    path <- file.path(folder, name)
    if (!file.exists(path) ||
          !identical(digest::digest(file = path, algo = "sha256"), pins[[name]])) {
      fail("invalid_configuration", "/card")
    }
  }
  list(folder = folder, catalog = jsonlite::fromJSON(file.path(folder, "catalog.json"),
    simplifyVector = FALSE
  ))
}

.oba_sr_admission <- function(id, schedule = TRUE) {
  source <- NULL
  fail <- function(code, path) .oba_sr_error(code, path, schedule, source)
  if (typeof(id) != "character" || !is.null(attributes(id)) || length(id) != 1L ||
        is.na(id) || !id %in% .oba_sr_ids(schedule)) {
    fail(if (schedule) "unknown_rule" else "rule", if (schedule) "/ruleId" else "/rule_id")
  }
  source <- .oba_sr_sources(schedule)[match(id, .oba_sr_ids(schedule))]
  card <- oba_describe(id)
  get <- .oba_econ_metadata_get
  capability <- get(get(card, "implementations"), "r")
  status <- get(capability, "status")
  if (typeof(status) != "character" || !is.null(attributes(status)) || length(status) != 1L ||
        is.na(status) || !status %in% c("implemented", "verified")) {
    fail("not_implemented", if (schedule) "/ruleId" else "/rule_id")
  }
  resources <- .oba_sr_resources(fail)
  expected <- resources$catalog[[id]]
  for (field in names(expected)) {
    if (!.oba_s6_metadata_equal(get(card, field), expected[[field]])) {
      fail("invalid_configuration", "/card")
    }
  }
  expected_path <- paste0("packages/r/R/", sub("^openfdd[.]", "", id), ".R")
  if (!identical(get(capability, "path"), expected_path) ||
        !identical(get(capability, "expressible"), TRUE) ||
        !"reason" %in% names(capability) || !is.null(get(capability, "reason"))) {
    fail("invalid_configuration", "/card")
  }
  list(id = id, source = source, schedule = schedule, resources = resources, fail = fail)
}

.oba_sr_available <- function() {
  ids <- c(.oba_sr_ids(), .oba_sr_ids(FALSE))
  ids[vapply(ids, function(id) {
    tryCatch(
      {
        .oba_sr_admission(id, id %in% .oba_sr_ids())
        TRUE
      },
      oba_schedule_reset_error = function(error) FALSE
    )
  }, FALSE)]
}
