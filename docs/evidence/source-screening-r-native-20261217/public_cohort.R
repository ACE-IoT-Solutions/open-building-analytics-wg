# Actual installed public APIs; fixture metadata alone controls admission.
args <- commandArgs(TRUE)
stopifnot(length(args) == 3L, !file.exists(args[2]))
root <- normalizePath(args[1])
output <- args[2]
mode <- args[3]
stopifnot(mode %in% c("exact", "generic", "diagnostics", "unavailable"))
dir.create(output, recursive = TRUE)
ns <- asNamespace("openbuildinganalytics")
manifest <- get(".oba_assert_package", ns, inherits = FALSE)(root)
save <- function(value, name) jsonlite::write_json(
  value, file.path(output, name), auto_unbox = TRUE, null = "null", na = "null", digits = NA
)
ids <- get(".oba_s6_ids", ns, inherits = FALSE)()
methods <- c(exact = "oba_run_screening", generic = "oba_run", diagnostics = "oba_run_with_diagnostics")
if (mode == "unavailable") {
  touches <- 0L
  poison <- function() { touches <<- touches + 1L; stop("Forced unavailable payload") }
  observations <- list()
  for (method in methods) {
    f <- getExportedValue("openbuildinganalytics", method)
    for (id in ids) {
      failure <- tryCatch({
        f(id, data = poison(), params = poison(), screening_binding = poison())
        "Unexpected acceptance"
      }, error = conditionMessage)
      stopifnot(grepl("not_implemented", failure, fixed = TRUE))
      observations[[length(observations) + 1L]] <- list(method = method, ruleId = id, failure = failure)
    }
  }
  stopifnot(touches == 0L, !any(ids %in% getExportedValue("openbuildinganalytics", "oba_rules")()))
  save(list(guards = observations, callerTouches = touches), "unavailable.json")
  cat("18 actual public unavailable guards PASS; zero input touches\n")
  quit(status = 0L)
}
stopifnot(all(ids %in% getExportedValue("openbuildinganalytics", "oba_rules")()))
f <- getExportedValue("openbuildinganalytics", methods[[mode]])
read <- function(path) jsonlite::fromJSON(path, simplifyVector = FALSE)
index <- file.path(root, "docs/evidence/source-screening-native-admission/_generated/requests.jsonl")
requests <- lapply(readLines(index, warn = FALSE), read)
stopifnot(length(requests) == 183L)
exact <- function(a, b) {
  if (is.null(a) || is.null(b)) return(identical(a, b))
  if (is.list(a) && is.list(b)) {
    if (length(a) != length(b)) return(FALSE)
    if (!is.null(names(a)) || !is.null(names(b))) {
      if (!setequal(names(a), names(b))) return(FALSE)
      return(all(vapply(names(b), function(k) exact(a[[k]], b[[k]]), FALSE)))
    }
    return(all(vapply(seq_along(b), function(i) exact(a[[i]], b[[i]]), FALSE)))
  }
  if (is.numeric(a) && is.numeric(b)) return(identical(as.double(a), as.double(b), num.eq = FALSE))
  identical(a, b)
}
completed <- list()
for (i in seq_along(requests)) {
  request <- requests[[i]]
  data <- structure(c(list(timestamp_utc = vapply(request$input$timestamps, function(t) t$value, "")),
                      request$input$columns), class = "data.frame",
                    row.names = seq_along(request$input$timestamps))
  actual <- tryCatch({
    value <- f(request$ruleId, data, request$params, screening_binding = request$screeningBinding)
    if (mode != "exact") {
      stopifnot(identical(value$timestamp_utc, data$timestamp_utc))
      if (mode == "diagnostics") {
        stopifnot(identical(attr(value, "diagnostics"), list()), is.null(attr(value, "sourceExecution")))
      }
      value <- list(profileId = attr(value, "profileId"), raw = as.list(value$raw),
                    confirmed = as.list(value$confirmed), summary = attr(value, "summary"),
                    sourceSummary = attr(value, "sourceSummary"))
    }
    list(value = value)
  }, oba_screening_error = function(error) list(error = list(
    code = error$code, path = error$path, message = conditionMessage(error),
    sourceSqlState = error$sourceSqlState, classification = error$classification
  )))
  expected_path <- file.path(root, request$expectedPath)
  stopifnot(identical(digest::digest(file = expected_path, algo = "sha256"), request$expectedSha256))
  expected <- read(expected_path)
  passed <- if (!is.null(expected$error)) {
    !is.null(actual$error) && all(vapply(names(expected$error), function(k) {
      exact(actual$error[[k]], expected$error[[k]])
    }, FALSE))
  } else !is.null(actual$value) && exact(actual$value, expected)
  filename <- sprintf("%03d.json", i - 1L)
  save(actual, filename)
  completed[[i]] <- list(ruleId = request$ruleId, caseId = request$caseId, observed = filename,
                        pass = passed, expectedPath = request$expectedPath,
                        expectedSha256 = request$expectedSha256)
  save(list(mode = mode, completed = completed), "progress.json")
  if (!passed) stop("FIRST public discrepancy retained: ", request$ruleId, "/", request$caseId)
}
get(".oba_assert_package", ns, inherits = FALSE)(root)
save(list(mode = mode, cases = length(completed), allPassed = TRUE,
          functions = length(manifest$functions), completed = completed), "complete.json")
cat(mode, ": 183 actual public cases PASS\n")
