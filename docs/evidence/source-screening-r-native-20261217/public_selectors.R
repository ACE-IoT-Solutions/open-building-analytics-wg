# Frozen dedicated-API selector domain, independent of catalog availability.
args <- commandArgs(TRUE)
stopifnot(length(args) == 1L, !file.exists(args[1]))
cases <- list(
  implementedOther = "g36.mzvav.fc01", unavailableOther = "g36.szvav.fc11",
  unknown = "unknown.rule", empty = "", missing = NA_character_,
  multiple = c("openfdd.cmd-1", "openfdd.vlv-1"),
  numeric = 1, null = NULL
)
touches <- 0L
poison <- function() { touches <<- touches + 1L; stop("Forced caller payload") }
rows <- lapply(names(cases), function(name) {
  observed <- tryCatch({
    openbuildinganalytics::oba_run_screening(
      cases[[name]], data = poison(), params = poison(), screening_binding = poison()
    )
    list(code = "accepted", path = NULL)
  }, error = function(e) list(code = e$code, path = e$path, message = conditionMessage(e)))
  list(case = name, actual = observed, pass = identical(observed$code, "unknown_rule") &&
         identical(observed$path, "/ruleId"))
})
jsonlite::write_json(list(cases = rows, callerTouches = touches), args[1],
                     auto_unbox = TRUE, null = "null", pretty = TRUE)
cat(sum(vapply(rows, `[[`, FALSE, "pass")), "/8 dedicated selector guards; touches", touches, "\n")
stopifnot(all(vapply(rows, `[[`, FALSE, "pass")), touches == 0L)
