#!/usr/bin/env Rscript
# Literal comparator mechanics; expected outcomes frozen before source repairs.
args <- commandArgs(TRUE)
if (length(args) != 1L) stop("provide source root")
root <- normalizePath(args[1L], mustWork = TRUE)
namespace <- asNamespace("openbuildinganalytics")
lookup <- function(name) base::get(name, envir = namespace, inherits = FALSE)
lookup(".oba_assert_package")(root)
source(file.path(root, "packages/r/conformance/vpacc.R"))
controls <- jsonlite::fromJSON(file.path(root,
  "docs/evidence/vpacc-r-native-20261216/controls/peer-repairs.json"), simplifyVector = FALSE)
convert <- function(value) {
  if (inherits(value, "oba_vp_number_token")) return(lookup(".oba_vp_number")(value, TRUE))
  if (is.list(value)) {
    out <- lapply(value, convert)
    attributes(out) <- attributes(value)
    return(out)
  }
  value
}
for (record in controls$jsonPairs) {
  actual <- convert(lookup(".oba_vp_json_parse")(record$actual))
  expected <- lookup(".oba_vp_json_parse")(record$expected)
  stopifnot(identical(vpacc_same(actual, expected, namespace), record$same))
}
case <- vpacc_read(file.path(root, "rules/vpacc/airflow/vectors/empty/case.json"), namespace)
registry <- lookup(".oba_vp_registry")("vpacc.airflow")
columns <- stats::setNames(rep(list(list()), length(registry$roles)), unname(registry$roles))
columns <- c(columns, stats::setNames(list(list()), ""))
actual <- lookup(".oba_vp_evaluate")("vpacc.airflow",
  list(timestamps = list(), equipment_ids = list(), columns = columns), case$vpaccBinding, case$params, TRUE)
expected <- vpacc_read(file.path(root,
  "docs/evidence/vpacc-rich-hand-contracts/_generated/expected/airflow/empty.json"), namespace)
stopifnot(vpacc_same(actual, expected, namespace))
lookup(".oba_assert_package")(root)
cat("VPACC literal comparer and original empty-history controls passed\n")
