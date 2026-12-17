# Installed export and literal canonical files only; no detector arithmetic or oracle writer.
economizer_differences <- function(actual, expected, profile) {
  if (!is.null(expected$error)) {
    if (!setequal(names(actual), "error") || !is.list(actual$error) ||
          !all(c("code", "path", "message") %in% names(actual$error)) ||
          !all(names(actual$error) %in% c("code", "path", "message", "sqlstate"))) {
      return("invalid complete error envelope shape")
    }
    for (key in c("code", "path", "message")) {
      value <- actual$error[[key]]
      if (typeof(value) != "character" || length(value) != 1L || is.na(value)) {
        return(paste0("error.", key, ": expected scalar text"))
      }
    }
    if (!nzchar(actual$error$code) || !nzchar(actual$error$message)) {
      return("empty error code/message")
    }
    if ("sqlstate" %in% names(actual$error) && !identical(actual$error$sqlstate, "22003")) {
      return("invalid source arithmetic SQLSTATE")
    }
    if (!all(names(expected) %in% c("profileId", "error"))) stop("Unknown source expectation field")
    if ("profileId" %in% names(expected) && !identical(expected$profileId, profile)) {
      stop("Original error profile annotation differs from admitted native profile")
    }
  }
  screening_differences(actual, expected)
}

economizer_conformance <- function(root, id, namespace) {
  lookup <- function(name) base::get(name, namespace, inherits = FALSE)
  lookup(".oba_econ_admission")(id)
  get <- lookup(".oba_ac_get")
  directory <- file.path(root, "rules", "openfdd", sub("^openfdd[.]", "", id), "vectors")
  cases <- sort(list.files(directory, "^case[.]json$", recursive = TRUE, full.names = TRUE),
    method = "radix"
  )
  if (!length(cases)) stop("No canonical economizer cases")
  public <- getExportedValue("openbuildinganalytics", "oba_run_economizer_csv_json")
  describe <- getExportedValue("openbuildinganalytics", "oba_describe")
  profile <- describe(id)$pipeline$economizerScreening$profileId
  results <- actuals <- list()
  for (path in cases) {
    case <- lookup(".oba_ac_json_parse")(readBin(path, "raw", file.info(path)$size))
    case_id <- lookup(".oba_ac_character")(get(case, "id", TRUE))
    if (is.null(case_id) || !nzchar(case_id)) stop("Invalid canonical economizer case identity")
    params <- get(case, "params", TRUE)
    if (is.null(params)) params <- lookup(".oba_ac_map")()
    if (!lookup(".oba_ac_object")(params, TRUE)) stop("Canonical parameters must be an object")
    poll <- get(case, "pollSeconds", TRUE)
    if (!is.null(poll)) {
      keys <- lookup(".oba_ac_keys")(params, TRUE)
      values <- lookup(".oba_ac_values")(params, TRUE)
      index <- which(vapply(keys, lookup(".oba_ac_equal"), FALSE, right = "pollSeconds"))
      if (length(index) && !identical(
        lookup(".oba_ac_number")(values[[index]], TRUE),
        lookup(".oba_ac_number")(poll, TRUE)
      )) {
        stop("Conflicting fixture pollSeconds")
      }
      if (!length(index)) index <- length(keys) + 1L
      keys[index] <- list("pollSeconds")
      values[index] <- list(poll)
      params <- lookup(".oba_ac_map")(keys, values)
    }
    configuration <- lookup(".oba_ac_map")(
      list("params", "economizerBinding"), list(params, get(case, "economizerBinding", TRUE))
    )
    configuration <- lookup(".oba_ac_json_write")(configuration)
    csv_path <- file.path(dirname(path), "input.csv")
    weather_path <- file.path(dirname(path), "weather.csv")
    text <- public(id,
      csv = readBin(csv_path, "raw", file.info(csv_path)$size),
      configuration = configuration, weather_csv = if (file.exists(weather_path)) {
        readBin(weather_path, "raw", file.info(weather_path)$size)
      } else {
        NULL
      }
    )
    actual <- jsonlite::fromJSON(text, simplifyVector = FALSE)
    expected <- jsonlite::fromJSON(
      file.path(dirname(path), "expected.json"),
      simplifyVector = FALSE
    )
    # Existing comparator is recursive typed/binary64 field comparison, never S6 science.
    differences <- economizer_differences(actual, expected, profile)
    results[[length(results) + 1L]] <- list(
      ruleId = id, caseId = case_id, level = 2L,
      pass = !length(differences), differences = I(differences),
      implementationVersion = as.character(utils::packageVersion("openbuildinganalytics")),
      runtimeVersion = R.version.string
    )
    actuals[[length(actuals) + 1L]] <- list(
      ruleId = id, caseId = case_id,
      economizerExecution = actual, rawJson = text, configurationJson = configuration
    )
    if (length(differences)) message(id, "/", case_id, ": ", paste(differences, collapse = ", "))
  }
  attr(results, "economizerActuals") <- actuals
  results
}
