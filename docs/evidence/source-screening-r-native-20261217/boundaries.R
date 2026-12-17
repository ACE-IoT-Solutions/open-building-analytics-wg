# Configuration/type observer only; never computes expected fault outputs.
args <- commandArgs(TRUE)
stopifnot(length(args) %in% c(2L, 3L), !file.exists(args[2]))
installed <- length(args) == 3L && identical(args[3], "installed")
root <- normalizePath(args[1])
output <- args[2]
dir.create(output, recursive = TRUE)
read <- function(p) jsonlite::fromJSON(p, simplifyVector = FALSE)
save <- function(x, name) jsonlite::write_json(
  x, file.path(output, name), auto_unbox = TRUE, null = "null", na = "null", digits = NA
)
environment <- if (installed) asNamespace("openbuildinganalytics") else new.env(parent = baseenv())
old <- paste0("openfdd_profile_", c("bigint", "numeric", "float", "clock", "summary", "temporal"), ".R")
paths <- file.path(root, "packages/r/R", c(old, list.files(
  file.path(root, "packages/r/R"), "^screening-.*[.]R$"
)))
pins <- stats::setNames(lapply(paths, function(p) digest::digest(file = p, algo = "sha256")), paths)
if (installed) {
  get(".oba_assert_package", environment, inherits = FALSE)(root)
} else {
  for (p in paths) sys.source(p, envir = environment)
}
function_named <- function(name) get(paste0(".oba_s6_", name), environment, inherits = FALSE)
packet <- read(file.path(root, "docs/evidence/source-screening-r-native-20261217/_generated/boundary-inputs.json"))
requests <- readLines(file.path(root, "docs/evidence/source-screening-native-admission/_generated/requests.jsonl"))
base <- read(requests[1])
decode <- function(control) switch(control$valueKind,
  boolean = TRUE, string = "1", null = NULL, infinity = Inf, nan = NaN,
  complex = 1 + 2i, subnormal = 5e-324, number = control$value
)
observe <- function(control) {
  value <- if (is.null(control$valueKind)) NULL else decode(control)
  if (control$scope == "parameter") {
    definition <- function_named("definition")(control$ruleId, if (installed) NULL else root)
    overrides <- stats::setNames(list(value), control$key)
    function_named("parameters")(definition, overrides)
    return(list(ok = TRUE))
  }
  if (control$scope == "cell") {
    return(list(missing = is.na(function_named("cell")(value))))
  }
  definition <- function_named("definition")(base$ruleId, if (installed) NULL else root)
  binding <- base$screeningBinding
  if (control$scope == "binding-blank") {
    binding[[control$field]] <- control$value
    function_named("binding")(definition, binding)
    return(list(ok = TRUE))
  }
  stopifnot(control$scope == "clock")
  stamps <- lapply(base$input$timestamps, function(t) t$value)
  stamps[1] <- list(value)
  data <- structure(c(list(timestamp_utc = stamps), base$input$columns),
                    class = "data.frame", row.names = seq_along(stamps))
  function_named("frame")(definition, data, binding)
  list(ok = TRUE)
}
completed <- list()
for (i in seq_along(packet$controls)) {
  control <- packet$controls[[i]]
  warnings <- character()
  actual <- tryCatch(withCallingHandlers(observe(control), warning = function(w) {
    warnings <<- c(warnings, conditionMessage(w))
    invokeRestart("muffleWarning")
  }), error = function(error) {
    list(code = error$code, path = error$path, message = conditionMessage(error),
         conditionClasses = as.list(class(error)))
  })
  expected <- control$expected
  passed <- all(vapply(names(expected), function(k) identical(actual[[k]], expected[[k]]), FALSE))
  completed[[i]] <- list(id = control$id, pass = passed, expected = expected,
                        actual = actual, warnings = as.list(warnings))
}
after <- stats::setNames(lapply(paths, function(p) digest::digest(file = p, algo = "sha256")), paths)
stopifnot(identical(pins, after))
failed <- sum(!vapply(completed, function(x) x$pass, FALSE))
save(list(runtime = R.version.string, source = pins, sourceUnchanged = TRUE,
          controls = length(completed), failed = failed, results = completed), "results.json")
cat(length(completed), "boundary controls;", failed, "failed\n")
if (failed) quit(status = 1L)
