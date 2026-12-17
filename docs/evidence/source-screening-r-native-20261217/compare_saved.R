# Comparison-only qualification against immutable saved evaluations; no kernel calls.
args <- commandArgs(TRUE)
stopifnot(length(args) == 2L, !file.exists(args[2]))
source(args[1])
root <- "/oba"
requests <- lapply(readLines(file.path(root,
  "docs/evidence/source-screening-native-admission/_generated/requests.jsonl"
)), jsonlite::fromJSON, simplifyVector = FALSE)
stopifnot(length(requests) == 183L)
rows <- list()
for (route in c("exact", "generic", "diagnostics")) {
  for (i in seq_along(requests)) {
    request <- requests[[i]]
    path <- file.path(root, request$expectedPath)
    stopifnot(identical(digest::digest(file = path, algo = "sha256"), request$expectedSha256))
    expected <- jsonlite::fromJSON(path, simplifyVector = FALSE)
    actual <- jsonlite::fromJSON(sprintf("/r-s6-public-final-%s/%03d.json", route, i - 1L),
                                simplifyVector = FALSE)
    value <- if (is.null(actual$error)) actual$value else actual
    differences <- screening_differences(value, expected)
    rows[[length(rows) + 1L]] <- list(route = route, ruleId = request$ruleId,
                                     caseId = request$caseId, pass = !length(differences))
    stopifnot(!length(differences))
  }
}
# Hand-authored controls test the comparison contract, never generate an expected rule result.
base <- list(profileId = "fixed", raw = list(TRUE, NULL, FALSE),
             confirmed = list(FALSE, NULL, FALSE),
             summary = list(activeSeconds = 0, status = "pass", reason = NULL),
             sourceSummary = list(faultHours = "0.00000000000000000000"))
stopifnot(!length(screening_differences(base, base)))
mutations <- list()
for (key in names(base)) {
  missing <- base
  missing[key] <- NULL
  mutations[[paste0("missing-", key)]] <- missing
}
extra <- base
extra$extra <- NULL
extra["extra"] <- list(NULL)
mutations$extra <- extra
for (key in c("summary", "sourceSummary")) {
  changed <- base
  changed[[key]]["extra"] <- list(NULL)
  mutations[[paste0("nested-extra-", key)]] <- changed
}
changed <- base
changed$raw[[1]] <- 1
mutations$booleanToNumber <- changed
changed <- base
changed$summary$activeSeconds <- -0
mutations$signedZero <- changed
changed <- base
changed$summary$activeSeconds <- .Machine$double.xmin
mutations$finiteNonzero <- changed
changed <- base
changed$sourceSummary$faultHours <- 0
mutations$decimalTextToNumber <- changed
changed <- base
changed$raw <- list(TRUE, FALSE)
mutations$arrayCardinality <- changed
rejected <- vapply(mutations, function(actual) length(screening_differences(actual, base)) > 0L, FALSE)
stopifnot(all(rejected), length(rows) == 549L, length(rejected) == 13L)
jsonlite::write_json(list(savedComparisons = rows, mutations = as.list(rejected),
                          evaluatorsRun = FALSE), args[2], auto_unbox = TRUE, pretty = TRUE)
cat("549 saved comparisons and13 exact-comparison mutation refusals PASS\n")
