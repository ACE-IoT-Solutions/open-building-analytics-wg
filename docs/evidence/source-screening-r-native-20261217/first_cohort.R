# Original inputs/expectations only; this observer contains no detector equations.
args <- commandArgs(TRUE)
stopifnot(length(args) %in% c(2L, 3L))
installed <- length(args) == 3L && identical(args[3], "installed")
root <- normalizePath(args[1], mustWork = TRUE)
output <- args[2]
stopifnot(!file.exists(output))
dir.create(output, recursive = TRUE)
read <- function(path) jsonlite::fromJSON(path, simplifyVector = FALSE)
save <- function(value, name) jsonlite::write_json(
  value, file.path(output, name), auto_unbox = TRUE, null = "null", na = "null",
  digits = NA, pretty = TRUE
)
old <- paste0("openfdd_profile_", c("bigint", "numeric", "float", "clock", "summary", "temporal"), ".R")
new <- list.files(file.path(root, "packages/r/R"), "^screening-.*[.]R$")
stopifnot(length(new) == 5L)
paths <- file.path(root, "packages/r/R", c(old, new))
pin <- function(paths) setNames(lapply(paths, function(p) {
  list(bytes = file.info(p)$size, sha256 = digest::digest(file = p, algo = "sha256"))
}), sub(paste0(root, "/"), "", paths, fixed = TRUE))
before <- pin(paths)
save(list(version = R.version.string, platform = R.version$platform,
          source = before, jsonlite = as.character(utils::packageVersion("jsonlite")),
          digest = as.character(utils::packageVersion("digest"))), "before.json")
environment <- if (installed) asNamespace("openbuildinganalytics") else new.env(parent = baseenv())
if (installed) {
  manifest <- get(".oba_assert_package", environment, inherits = FALSE)(root)
  save(list(functions = length(manifest$functions), resources =
              system.file("source-screening", package = "openbuildinganalytics")), "installed.json")
} else {
  for (path in paths) sys.source(path, envir = environment)
}
candidate <- get(".oba_screening_candidate", environment, inherits = FALSE)
index_path <- file.path(root, "docs/evidence/source-screening-native-admission/_generated/requests.jsonl")
requests <- lapply(readLines(index_path, warn = FALSE), function(line) read(line))
stopifnot(length(requests) == 183L)
exact <- function(actual, expected) {
  if (is.null(actual) || is.null(expected)) return(identical(actual, expected))
  if (is.list(actual) && is.list(expected)) {
    if (length(actual) != length(expected)) return(FALSE)
    if (!is.null(names(actual)) || !is.null(names(expected))) {
      if (!identical(sort(names(actual)), sort(names(expected)))) return(FALSE)
      return(all(vapply(names(expected), function(k) exact(actual[[k]], expected[[k]]), FALSE)))
    }
    return(all(vapply(seq_along(expected), function(i) exact(actual[[i]], expected[[i]]), FALSE)))
  }
  if (is.numeric(actual) && is.numeric(expected)) {
    return(identical(as.double(actual), as.double(expected), num.eq = FALSE))
  }
  identical(actual, expected)
}
completed <- list()
for (i in seq_along(requests)) {
  request <- requests[[i]]
  expected_path <- file.path(root, request$expectedPath)
  stopifnot(identical(digest::digest(file = expected_path, algo = "sha256"), request$expectedSha256))
  expected <- read(expected_path)
  input <- request$input
  stopifnot(all(vapply(input$timestamps, function(t) identical(t$kind, "Utc"), FALSE)))
  # List columns preserve numeric/boolean/string/null kinds instead of coercing rows.
  data <- structure(c(list(timestamp_utc = vapply(input$timestamps, function(t) t$value, "")),
                      input$columns), class = "data.frame", row.names = seq_along(input$timestamps))
  observed <- tryCatch(
    list(value = candidate(request$ruleId, data, request$params,
                           screening_binding = request$screeningBinding,
                           root = if (installed) NULL else root)),
    oba_screening_error = function(error) list(error = list(
      code = error$code, path = error$path, message = error$message,
      sourceSqlState = error$sourceSqlState, classification = error$classification
    ))
  )
  filename <- sprintf("%03d.json", i - 1L)
  save(observed, filename)
  if (!is.null(expected$error)) {
    # Four original SQL error witnesses pin only these three fields, not full R errors.
    wanted <- expected$error
    passed <- !is.null(observed$error) && all(vapply(names(wanted), function(k) {
      exact(observed$error[[k]], wanted[[k]])
    }, FALSE))
    scope <- "original-code-sqlstate-classification-projection"
  } else {
    passed <- !is.null(observed$value) && exact(observed$value, expected)
    scope <- "complete-five-field-envelope"
  }
  completed[[i]] <- list(ruleId = request$ruleId, caseId = request$caseId,
                        observed = filename, expectedPath = request$expectedPath,
                        expectedSha256 = request$expectedSha256, pass = passed, scope = scope)
  save(list(completed = completed), "progress.json")
  if (!passed) stop("FIRST discrepancy preserved at ", request$ruleId, "/", request$caseId)
}
after <- pin(paths)
stopifnot(identical(before, after))
save(list(cases = length(completed), allPassed = TRUE, sourceUnchanged = TRUE,
          source = after, completed = completed), "complete.json")
cat("FIRST private native R six-screen cohort: 183 PASS\n")
