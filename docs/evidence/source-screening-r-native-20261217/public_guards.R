# Installed exported calls; alter fixture assets only, restore every original byte.
args <- commandArgs(TRUE)
stopifnot(length(args) == 2L, !file.exists(args[2]))
root <- normalizePath(args[1])
ns <- asNamespace("openbuildinganalytics")
lookup <- function(name) get(name, ns, inherits = FALSE)
lookup(".oba_assert_package")(root)
touches <- 0L
poison <- function() { touches <<- touches + 1L; stop("Forced caller payload") }
methods <- c("oba_run_screening", "oba_run", "oba_run_with_diagnostics")
observations <- list()
check <- function(id, method, expected, path, streaming = FALSE) {
  f <- getExportedValue("openbuildinganalytics", method)
  actual <- tryCatch({
    f(id, data = poison(), params = poison(), screening_binding = poison(),
      streaming = streaming)
    stop("Unexpected acceptance")
  }, oba_screening_error = function(e) list(code = e$code, path = e$path))
  observations[[length(observations) + 1L]] <<- list(
    ruleId = id, method = method, code = actual$code, path = actual$path,
    expectedCode = expected, expectedPath = path
  )
  jsonlite::write_json(observations, paste0(args[2], ".progress.json"),
                       auto_unbox = TRUE, pretty = TRUE)
  stopifnot(identical(actual$code, expected), identical(actual$path, path), touches == 0L)
}
mutations <- list(
  family = function(card) { card$family <- "other"; card },
  specVersion = function(card) { card$specVersion <- "0.0.0"; card },
  pipeline = function(card) { card$pipeline$sourceScreening$sourceRuleId <- "other"; card },
  roles = function(card) { card$roles$required <- list(); card },
  parameters = function(card) { card$parameters[[1]]$default <- -1; card },
  logic = function(card) { card$logic$steps <- list(); card },
  implementations = function(card) { card$implementations$r$path <- "other.R"; card }
)
for (id in lookup(".oba_s6_ids")()) {
  for (method in methods) {
    check(id, method, "unsupported_streaming", "/streaming", TRUE)
  }
  path <- system.file("cards", paste0(id, ".json"), package = "openbuildinganalytics",
                      mustWork = TRUE)
  original <- readBin(path, "raw", file.info(path)$size)
  card <- jsonlite::fromJSON(rawToChar(original), simplifyVector = FALSE)
  tryCatch({
    for (field in names(mutations)) {
      changed <- mutations[[field]](card)
      jsonlite::write_json(changed, path, auto_unbox = TRUE, pretty = TRUE, digits = NA)
      pointer <- if (field == "implementations") "/card/implementations/r" else
        paste0("/card/", field)
      for (method in methods) check(id, method, "invalid_card", pointer)
      writeBin(original, path)
    }
  }, finally = writeBin(original, path))
  stopifnot(identical(original, readBin(path, "raw", file.info(path)$size)))
}
lookup(".oba_assert_package")(root)
stopifnot(length(observations) == 144L, touches == 0L)
jsonlite::write_json(list(guards = observations, callerTouches = touches,
                          allRestored = TRUE), args[2], auto_unbox = TRUE, pretty = TRUE)
cat("18 streaming and126 metadata guards PASS; zero caller touches; assets restored\n")
