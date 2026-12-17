# Canonical vectors through the installed public CSV API; no evaluator injection.
screening_configuration <- function(case, namespace) {
  lookup <- function(name) base::get(name, namespace, inherits = FALSE)
  get <- lookup(".oba_ac_get")
  params <- get(case, "params", TRUE)
  if (is.null(params)) params <- lookup(".oba_ac_map")()
  if (!lookup(".oba_ac_object")(params, TRUE)) {
    stop("Canonical screening parameters must be an object")
  }
  poll <- get(case, "pollSeconds", TRUE)
  if (!is.null(poll)) {
    keys <- lookup(".oba_ac_keys")(params, TRUE)
    values <- lookup(".oba_ac_values")(params, TRUE)
    index <- which(vapply(keys, lookup(".oba_ac_equal"), FALSE, right = "pollSeconds"))
    if (!length(index)) index <- length(keys) + 1L
    keys[index] <- list("pollSeconds")
    values[index] <- list(poll)
    params <- lookup(".oba_ac_map")(keys, values)
  }
  configuration <- lookup(".oba_ac_map")(
    list("params", "screeningBinding"),
    list(params, get(case, "screeningBinding", TRUE))
  )
  lookup(".oba_ac_json_write")(configuration)
}

screening_conformance <- function(root, id, namespace) {
  lookup <- function(name) base::get(name, namespace, inherits = FALSE)
  lookup(".oba_s6_admission")(id)
  directory <- file.path(root, "rules", "openfdd", sub("^openfdd[.]", "", id), "vectors")
  cases <- sort(list.files(
    directory, "^case[.]json$",
    recursive = TRUE, full.names = TRUE
  ), method = "radix")
  if (!length(cases)) stop("No canonical source-screening cases")
  public <- getExportedValue("openbuildinganalytics", "oba_run_screening_csv_json")
  results <- list()
  actuals <- list()
  for (path in cases) {
    case <- lookup(".oba_ac_json_parse")(readBin(path, "raw", file.info(path)$size))
    case_id <- lookup(".oba_ac_character")(lookup(".oba_ac_get")(case, "id", TRUE))
    if (is.null(case_id) || !nzchar(case_id)) stop("Invalid canonical case identity")
    configuration <- screening_configuration(case, namespace)
    csv_path <- file.path(dirname(path), "input.csv")
    # R promises defer this read until the actual export has admitted configuration.
    text <- public(id,
      csv = readBin(csv_path, "raw", file.info(csv_path)$size),
      configuration = configuration
    )
    actual <- jsonlite::fromJSON(text, simplifyVector = FALSE)
    expected_path <- file.path(dirname(path), "expected.json")
    expected <- jsonlite::fromJSON(expected_path, simplifyVector = FALSE)
    differences <- screening_differences(actual, expected)
    results[[length(results) + 1L]] <- list(
      ruleId = id, caseId = case_id, level = 2L,
      pass = !length(differences), differences = I(differences),
      implementationVersion = as.character(utils::packageVersion("openbuildinganalytics")),
      runtimeVersion = R.version.string
    )
    actuals[[length(actuals) + 1L]] <- list(
      ruleId = id, caseId = case_id, sourceScreeningExecution = actual,
      rawJson = text, configurationJson = configuration
    )
    if (length(differences)) {
      message(id, "/", case_id, ": ", paste(differences, collapse = ", "))
    }
  }
  attr(results, "screeningActuals") <- actuals
  results
}
