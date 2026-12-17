# Read a closed literal snapshot from the original shared DATA-ONLY decoders.
# Installed kernels never invoke Python, PostgreSQL or another scientific engine.
source_profiles_conformance <- function(root, id, namespace) {
  lookup <- function(name) base::get(name, namespace, inherits = FALSE)
  schedule <- id %in% lookup(".oba_sr_ids")()
  lookup(".oba_sr_admission")(id, schedule)
  context <- aircx_context(namespace)
  path <- file.path(root, "packages/r/conformance/_generated/source-profile-fixtures.json")
  if (!file.exists(path) || digest::digest(file = path, algo = "sha256") !=
        "d9646a2bacef9f1013ae66ebe42d40899c9525108ac220a6f47241ddad2bd53e") {
    stop("Original schedule/RESET literal comparison snapshot differs")
  }
  frozen <- aircx_read(path, context)
  if (!context$equal(context$get(frozen, "format", TRUE), "r-original-source-fixtures-v1")) {
    stop("Unknown literal source snapshot format")
  }
  pins <- context$get(frozen, "sourceFiles", TRUE)
  keys <- context$keys(pins, TRUE)
  hashes <- context$values(pins, TRUE)
  for (i in seq_along(keys)) {
    name <- context$text(keys[[i]])
    expected <- context$text(hashes[[i]])
    if (is.null(name) || is.null(expected) || !file.exists(file.path(root, name)) ||
          digest::digest(file = file.path(root, name), algo = "sha256") != expected) {
      stop("Original source decoder/input witness differs")
    }
  }
  records <- context$array(context$get(frozen, "records", TRUE), TRUE)
  records <- Filter(function(record) {
    context$equal(context$get(record, "ruleId", TRUE), id)
  }, records)
  counts <- c(
    "openfdd.sched-1" = 109L, "openfdd.sched-247" = 118L,
    "openfdd.sched-motor-offhrs" = 147L, "openfdd.short-cycle" = 151L,
    "openfdd.reset-1" = 43L, "openfdd.trim-1" = 27L
  )
  if (length(records) != counts[[id]]) stop("Original literal source membership differs")
  directory <- file.path(root, "rules/openfdd", sub("^openfdd[.]", "", id), "vectors")
  filename <- if (schedule) "request.json" else "case.json"
  actual_paths <- list.files(directory, paste0("^", sub("[.]", "[.]", filename), "$"),
    recursive = TRUE, full.names = TRUE
  )
  expected_paths <- vapply(records, function(record) {
    file.path(directory, context$text(context$get(record, "caseId", TRUE)), filename)
  }, "")
  if (!setequal(actual_paths, expected_paths) || anyDuplicated(expected_paths)) {
    stop("Canonical source-profile file membership differs")
  }
  public <- getExportedValue("openbuildinganalytics", if (schedule) {
    "oba_run_schedule_runtime_json"
  } else {
    "oba_run_reset_trim_json"
  })
  results <- actuals <- list()
  identities <- character()
  for (record in records) {
    case_id <- context$text(context$get(record, "caseId", TRUE))
    if (is.null(case_id) || !nzchar(case_id) || case_id %in% identities) {
      stop("Invalid or duplicate literal source identity")
    }
    identities <- c(identities, case_id)
    request <- context$get(record, "request", TRUE)
    bytes <- lookup(".oba_ac_utf8_bytes")(lookup(".oba_ac_points")(request, TRUE))
    text <- public(id, bytes)
    actual <- context$parse(text)
    expected <- context$get(record, "expected", TRUE)
    passed <- source_profiles_same(actual, expected, context)
    results[[length(results) + 1L]] <- list(
      ruleId = id, caseId = case_id, level = 2L,
      pass = passed, differences = I(if (passed) character() else "complete source body differs"),
      implementationVersion = as.character(utils::packageVersion("openbuildinganalytics")),
      runtimeVersion = R.version.string
    )
    actuals[[length(actuals) + 1L]] <- list(
      ruleId = id, caseId = case_id, rawJson = text,
      originalRequestUtf8Hex = paste(sprintf("%02x", as.integer(bytes)), collapse = "")
    )
    if (!passed) message(id, "/", case_id, ": complete original source body differs")
  }
  attr(results, "sourceProfileActuals") <- actuals
  results
}
