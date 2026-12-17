# Owned installed-library negative checks, after terminal positive campaigns.
args <- commandArgs(TRUE)
stopifnot(length(args) == 2L, !file.exists(args[2]))
root <- normalizePath(args[1])
ns <- asNamespace("openbuildinganalytics")
assert_package <- get(".oba_assert_package", ns, inherits = FALSE)
definition <- get(".oba_s6_definition", ns, inherits = FALSE)
manifest <- assert_package(root)
ids <- paste0("openfdd.", c("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1"))
touches <- 0L
poison <- function() {
  touches <<- touches + 1L
  stop("Forced unavailable argument")
}
default <- list()
for (name in c("oba_run", "oba_run_with_diagnostics")) {
  f <- get(name, ns, inherits = FALSE)
  for (id in ids) {
    message <- tryCatch({
      f(id, data = poison(), params = poison())
      "Unexpected acceptance"
    }, error = conditionMessage)
    stopifnot(grepl("not_implemented", message, fixed = TRUE))
    default[[length(default) + 1L]] <- list(ruleId = id, functionName = name, message = message)
  }
}
stopifnot(touches == 0L)
folder <- system.file("source-screening", package = "openbuildinganalytics", mustWork = TRUE)
files <- list.files(folder, full.names = TRUE)
stopifnot(length(files) == 7L)
probe <- function(path) {
  original <- readBin(path, "raw", n = file.info(path)$size)
  on.exit(writeBin(original, path))
  writeBin(c(original, charToRaw("\n")), path)
  rejected <- tryCatch({ assert_package(root); FALSE }, error = function(e) TRUE)
  selected <- if (basename(path) == "manifest.json") ids[1] else {
    paste0("openfdd.", sub("[.]json$", "", basename(path)))
  }
  outcome <- tryCatch({ definition(selected); "accepted" },
                      oba_screening_error = function(e) e$code)
  stopifnot(rejected, identical(outcome, "invalid_profile_binding"))
  list(file = basename(path), originalSha256 = digest::digest(original, algo = "sha256", serialize = FALSE),
       selectedRuleId = selected, manifestRefused = rejected, privateDefinitionCode = outcome)
}
resources <- lapply(files, probe)
assert_package(root)
jsonlite::write_json(list(runtime = R.version.string, functions = length(manifest$functions),
                         defaultPreaccess = default, callerInputTouches = touches,
                         resourceTampering = resources, restoredPackageVerified = TRUE),
                    args[2], auto_unbox = TRUE, pretty = TRUE, null = "null")
cat("12 unavailable preaccess guards; 7 restored resource-tamper checks PASS\n")
