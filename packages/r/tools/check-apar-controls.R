#!/usr/bin/env Rscript
# Original hand authorities plus explicitly scoped candidate regression controls.
args <- commandArgs(TRUE)
option <- function(name) {
  i <- match(name, args)
  if (is.na(i) || i == length(args)) stop(paste("required option", name))
  args[i + 1L]
}
root <- normalizePath(option("--root"), mustWork = TRUE)
out <- option("--out")
if (file.exists(out)) stop("refusing to replace an existing APAR control receipt")
namespace <- asNamespace("openbuildinganalytics")
lookup <- function(name) get(name, envir = namespace, inherits = FALSE)
lookup(".oba_source_assert_cli")(root, "packages/r/tools/check-apar-controls.R")
for (name in c("helpers", "binding", "pointwise", "arithmetic", "clock", "ingress")) {
  source(file.path(root, "packages/r/tools", paste0("apar-control-", name, ".R")))
}
authority <- lookup(".oba_apar_read_json")(file.path(root,
  "docs/evidence/apar-r-native-20261216/_generated/authority-before.json"))
check_authority <- function() {
  for (relative in names(authority$files)) {
    path <- file.path(root, relative)
    expected <- authority$files[[relative]]
    if (!file.exists(path) || file.info(path)$size != expected$bytes ||
        digest::digest(file = path, algo = "sha256") != expected$sha256) {
      stop(paste("original APAR authority drift", relative))
    }
  }
}
check_authority()
results <- list(
  pointwise = apar_control_pointwise(root), context = apar_control_context(root),
  temporal = apar_control_temporal(root), transition = apar_control_transition(root),
  configuration = apar_control_configuration(root), binding = apar_control_binding_cases(root),
  arithmetic = apar_control_arithmetic(root), clocks = apar_control_clocks(root),
  displayedBoundary = apar_control_boundaries(root), identifiersAndPointers = apar_control_identifiers(root),
  csv = apar_control_csv(root), predeclaredJsonAndClockGuards = apar_control_json_guards(root),
  typedUnknownSelector = apar_control_unknown_selector(root),
  quotedEmptyCsvRecords = apar_control_csv_records(root)
)
writer_tokens <- apar_control_cross_parser(root)
check_authority()
lookup(".oba_source_assert_cli")(root, "packages/r/tools/check-apar-controls.R")
receipt <- list(status = "pass", scope = "Independent hand controls through private installed candidate functions",
  limits = "Overlapping witnesses are not disjoint conformance cases. No public admission,351 full-field parity, runtime-version or performance claim.",
  sourceBase = authority$base, originalPins = length(authority$files), groups = results,
  writerCrossParserTokens = writer_tokens,
  crossParserLimit = "Standard Python json roundtrip is a separate verifier; not claimed by this R receipt")
writeLines(lookup(".oba_apar_json")(receipt), out, useBytes = TRUE)
