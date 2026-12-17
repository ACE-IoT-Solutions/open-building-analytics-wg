# Actual installed exports: canonical unavailable metadata must precede all payloads.
args <- commandArgs(TRUE)
stopifnot(length(args) == 2L, !file.exists(args[2]))
ns <- asNamespace("openbuildinganalytics")
lookup <- function(name) base::get(name, ns, inherits = FALSE)
lookup(".oba_assert_package")(normalizePath(args[1]))
touches <- 0L
poison <- function() { touches <<- touches + 1L; stop("Unavailable payload was forced") }
rows <- list()
ids <- lookup(".oba_s6_ids")()
for (id in ids) {
  for (method in c("oba_run_screening", "oba_run", "oba_run_with_diagnostics")) {
    public <- getExportedValue("openbuildinganalytics", method)
    actual <- tryCatch({
      public(id, data = poison(), params = poison(), screening_binding = poison(),
             streaming = poison())
      stop("Unexpected unavailable acceptance")
    }, oba_not_implemented = function(e) list(classes = class(e), message = conditionMessage(e)))
    rows[[length(rows) + 1L]] <- list(ruleId = id, method = method, actual = actual)
  }
  for (method in c("oba_run_screening_json", "oba_run_screening_csv_json")) {
    public <- getExportedValue("openbuildinganalytics", method)
    text <- if (method == "oba_run_screening_json") {
      public(id, request = poison(), streaming = poison())
    } else public(id, csv = poison(), configuration = poison(), streaming = poison())
    value <- jsonlite::fromJSON(text, simplifyVector = FALSE)
    stopifnot(identical(names(value), "error"), setequal(names(value$error), c(
      "code", "path", "message", "sourceSqlState", "classification"
    )), identical(value$error$code, "not_implemented"),
    identical(value$error$path, "/ruleId"), is.null(value$error$sourceSqlState),
    is.null(value$error$classification))
    rows[[length(rows) + 1L]] <- list(ruleId = id, method = method, rawJson = text, actual = value)
  }
}
stopifnot(length(rows) == 30L, touches == 0L,
          !any(ids %in% openbuildinganalytics::oba_rules()))
lookup(".oba_assert_package")(normalizePath(args[1]))
jsonlite::write_json(list(guards = rows, callerTouches = touches), args[2],
                     auto_unbox = TRUE, null = "null", pretty = TRUE)
cat("30 actual installed public unavailable guards PASS; zero caller touches\n")
