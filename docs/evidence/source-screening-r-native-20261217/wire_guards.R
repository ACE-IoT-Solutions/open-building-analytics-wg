# Installed public rejection controls. Run only against a disposable library clone.
# The source profile, seven metadata checks, and typed selector domain establish
# expectations; this observer never constructs a scientific expected result.
args <- commandArgs(TRUE)
stopifnot(length(args) == 2L, !file.exists(args[2]))
root <- normalizePath(args[1])
output <- args[2]
dir.create(output, recursive = TRUE)
ns <- asNamespace("openbuildinganalytics")
lookup <- function(name) base::get(name, ns, inherits = FALSE)
lookup(".oba_assert_package")(root)
touches <- 0L
poison <- function() { touches <<- touches + 1L; stop("Forced caller payload") }
methods <- c("oba_run_screening_json", "oba_run_screening_csv_json")
rows <- list()
save <- function(value, path) jsonlite::write_json(
  value, file.path(output, path), auto_unbox = TRUE, null = "null",
  na = "null", digits = NA, pretty = TRUE
)
check <- function(case, id, method, code, path, streaming = FALSE,
                  document = NULL) {
  public <- getExportedValue("openbuildinganalytics", method)
  raw_json <- NULL
  actual <- tryCatch({
    raw_json <- if (method == "oba_run_screening_json") {
      public(id, request = if (is.null(document)) poison() else document,
             streaming = streaming)
    } else {
      public(id, csv = poison(),
             configuration = if (is.null(document)) poison() else document,
             streaming = streaming)
    }
    list(rawJson = raw_json, value = jsonlite::fromJSON(raw_json, simplifyVector = FALSE))
  }, error = function(e) list(
    rawJson = raw_json,
    unexpectedCondition = list(classes = class(e), message = conditionMessage(e))
  ))
  filename <- sprintf("%03d.json", length(rows))
  save(actual, filename)
  error <- actual$value$error
  pass <- is.null(actual$unexpectedCondition) &&
    identical(names(actual$value), "error") &&
    setequal(names(error), c("code", "path", "message", "sourceSqlState", "classification")) &&
    identical(error$code, code) && identical(error$path, path) &&
    is.character(error$message) && length(error$message) == 1L &&
    is.null(error$sourceSqlState) && is.null(error$classification) && touches == 0L
  rows[[length(rows) + 1L]] <<- list(
    case = case, method = method, ruleId = id, observed = filename,
    expectedCode = code, expectedPath = path, pass = pass, callerTouches = touches
  )
  save(list(completed = rows), "progress.json")
  if (!pass) stop("FIRST guard discrepancy: ", case, "/", method)
}
selectors <- list(
  implementedOther = "g36.mzvav.fc01", unavailableOther = "g36.szvav.fc11",
  unknown = "unknown.rule", empty = "", missing = NA_character_,
  multiple = c("openfdd.cmd-1", "openfdd.vlv-1"), numeric = 1, null = NULL
)
for (name in names(selectors)) {
  for (method in methods) {
    check(paste0("selector/", name), selectors[[name]], method, "unknown_rule", "/ruleId")
  }
}
streaming_values <- list(TRUE, NA, NULL, 0, 1, list(FALSE), c(FALSE, FALSE))
mutations <- list(
  family = function(card) { card$family <- "other"; card },
  specVersion = function(card) { card$specVersion <- "0.0.0"; card },
  pipeline = function(card) { card$pipeline$sourceScreening$sourceRuleId <- "other"; card },
  roles = function(card) { card$roles$required <- list(); card },
  parameters = function(card) { card$parameters[[1]]$default <- -1; card },
  logic = function(card) { card$logic$steps <- list(); card },
  implementations = function(card) { card$implementations$r$path <- "other.R"; card }
)
documents <- list(
  syntax = list(text = "not-json", code = "invalid_input", path = NULL),
  array = list(text = "[]", code = "invalid_input", path = NULL),
  unknownParameter = list(
    text = '{"params":{"unknown":1},"screeningBinding":null}',
    code = "invalid_parameter", path = "/params/unknown"
  ),
  parameterBounds = list(
    text = '{"params":{"pollSeconds":0},"screeningBinding":null}',
    code = "invalid_parameter", path = "/params/pollSeconds"
  ),
  parameterKind = list(
    text = '{"params":true,"screeningBinding":null}',
    code = "invalid_parameter", path = "/params"
  ),
  binding = list(
    text = '{"params":{},"screeningBinding":null}',
    code = "invalid_binding", path = "/screeningBinding"
  ),
  roleMapping = list(
    text = paste0('{"params":{},"screeningBinding":{"equipmentId":"x",',
                  '"resolvedProofProvenance":"p","sourceRoleColumns":{}}}'),
    code = "invalid_binding", path = "/screeningBinding/sourceRoleColumns"
  )
)
for (id in lookup(".oba_s6_ids")()) {
  for (i in seq_along(streaming_values)) {
    for (method in methods) {
      check(paste0("streaming/", i), id, method, "unsupported_streaming", "/streaming",
            streaming = streaming_values[[i]])
    }
  }
  path <- system.file("cards", paste0(id, ".json"), package = "openbuildinganalytics",
                      mustWork = TRUE)
  original <- readBin(path, "raw", file.info(path)$size)
  card <- jsonlite::fromJSON(rawToChar(original), simplifyVector = FALSE)
  tryCatch({
    for (field in names(mutations)) {
      jsonlite::write_json(mutations[[field]](card), path,
                           auto_unbox = TRUE, null = "null", na = "null",
                           digits = NA, pretty = TRUE)
      pointer <- if (field == "implementations") "/card/implementations/r" else
        paste0("/card/", field)
      for (method in methods) {
        check(paste0("metadata/", field), id, method, "invalid_card", pointer,
              streaming = poison())
      }
      writeBin(original, path)
    }
  }, finally = writeBin(original, path))
  stopifnot(identical(original, readBin(path, "raw", file.info(path)$size)))
  for (name in names(documents)) {
    document <- documents[[name]]
    for (method in methods) {
      pointer <- document$path
      if (is.null(pointer)) pointer <- if (method == "oba_run_screening_json") {
        "/request"
      } else "/configuration"
      check(paste0("configuration/", name), id, method, document$code, pointer,
            document = document$text)
    }
  }
}
lookup(".oba_assert_package")(root)
stopifnot(length(rows) == 268L, touches == 0L)
save(list(guards = rows, callerTouches = touches, allRestored = TRUE), "complete.json")
cat("268 actual installed JSON/CSV rejection controls PASS; zero caller touches\n")
