#!/usr/bin/env Rscript
suppressPackageStartupMessages(library(openbuildinganalytics))
args <- commandArgs(trailingOnly = TRUE)
root <- normalizePath(args[1], mustWork = TRUE)
namespace <- asNamespace("openbuildinganalytics")
assert_source <- get(".oba_assert_package", namespace, inherits = FALSE)
assert_source(root)
temporary <- tempfile("oba-r-provenance-")
dir.create(temporary)
cases <- c(
  "R/rule-g36-mzvav-fc01.R", "conformance/digest.R",
  "inst/cards/g36.mzvav.fc01.json", "canonical-card"
)
for (relative in cases) {
  selected <- file.path(temporary, gsub("[/.-]", "_", relative))
  dir.create(selected)
  dir.create(file.path(selected, "packages"))
  stopifnot(file.copy(file.path(root, "packages/r"), file.path(selected, "packages"), recursive = TRUE))
  embedded <- jsonlite::fromJSON(system.file("source-manifest.json",
    package = "openbuildinganalytics", mustWork = TRUE
  ), simplifyVector = FALSE)
  canonical <- grep("^rules/", names(embedded$files), value = TRUE)
  for (relative_card in canonical) {
    target <- file.path(selected, relative_card)
    dir.create(dirname(target), recursive = TRUE, showWarnings = FALSE)
    stopifnot(file.copy(file.path(root, relative_card), target))
  }
  dir.create(file.path(selected, "conformance"))
  for (name in c("provenance.py", "results.schema.json", "aircx.py")) {
    if (file.exists(file.path(root, "conformance", name))) {
      stopifnot(file.copy(file.path(root, "conformance", name), file.path(selected, "conformance")))
    }
  }
  changed <- if (relative == "canonical-card") {
    file.path(selected, "rules/g36.mzvav/fc01/card.yaml")
  } else {
    file.path(selected, "packages/r", relative)
  }
  if (grepl("[.](json|yaml)$", changed)) {
    card <- jsonlite::fromJSON(changed, simplifyVector = FALSE)
    card$revision <- card$revision + 1
    jsonlite::write_json(card, changed, auto_unbox = TRUE)
  } else if (grepl("^R/", relative)) {
    writeLines(".oba_fc01 <- function(v, p) FALSE", changed)
  } else {
    cat("\n# changed helper origin\n", file = changed, append = TRUE)
  }
  report <- file.path(selected, "must-not-exist.json")
  status <- suppressWarnings(system2(file.path(R.home("bin"), "Rscript"),
    c(
      shQuote(file.path(root, "packages/r/conformance/run.R")), "--root",
      shQuote(selected), "--out", shQuote(report)
    ),
    stdout = FALSE, stderr = FALSE
  ))
  stopifnot(status != 0L, !file.exists(report))
}
# The actual executing CLI is bound by bytes, not merely the selected --root.
cli_copy <- file.path(temporary, "identical-cli.R")
stopifnot(file.copy(file.path(root, "packages/r/conformance/run.R"), cli_copy))
report <- file.path(temporary, "identical-copy.json")
status <- system2(file.path(R.home("bin"), "Rscript"),
  c(shQuote(cli_copy), "--root", shQuote(root), "--out", shQuote(report),
    "--rules", "g36.mzvav.fc01"),
  stdout = FALSE, stderr = FALSE
)
stopifnot(status == 0L, file.exists(report))
cat("\n# stale CLI origin\n", file = cli_copy, append = TRUE)
report <- file.path(temporary, "stale-cli-must-not-exist.json")
status <- suppressWarnings(system2(file.path(R.home("bin"), "Rscript"),
  c(shQuote(cli_copy), "--root", shQuote(root), "--out", shQuote(report)),
  stdout = FALSE, stderr = FALSE
))
stopifnot(status != 0L, !file.exists(report))
# An installed body mismatch must fail even when source and embedded file hashes match.
original <- get(".oba_fc01", namespace, inherits = FALSE)
unlockBinding(".oba_fc01", namespace)
assign(".oba_fc01", function(v, p) FALSE, namespace)
lockBinding(".oba_fc01", namespace)
rejected <- tryCatch(
  {
    assert_source(root)
    FALSE
  },
  error = function(e) TRUE
)
unlockBinding(".oba_fc01", namespace)
assign(".oba_fc01", original, namespace)
lockBinding(".oba_fc01", namespace)
stopifnot(rejected)
# Identical formals/body cannot justify a foreign lexical helper environment.
foreign <- original
environment(foreign) <- new.env(parent = namespace)
unlockBinding(".oba_fc01", namespace)
assign(".oba_fc01", foreign, namespace)
lockBinding(".oba_fc01", namespace)
rejected <- tryCatch(
  {
    assert_source(root)
    FALSE
  },
  error = function(e) TRUE
)
unlockBinding(".oba_fc01", namespace)
assign(".oba_fc01", original, namespace)
lockBinding(".oba_fc01", namespace)
stopifnot(rejected)
# Startup globals must never mask the verified native namespace entrypoints.
profile <- file.path(temporary, "shadow-profile.R")
sentinel <- file.path(temporary, "shadow-was-called")
loaded <- file.path(temporary, "profile-was-loaded")
writeLines(c(
  paste0("writeLines('loaded', ", encodeString(loaded, quote = "\""), ")"),
  paste0("oba_rules <- function(...) { writeLines('called', ", encodeString(sentinel, quote = "\""), "); stop('shadow') }"),
  "oba_run <- oba_rules"
), profile, useBytes = TRUE)
report <- file.path(temporary, "startup-shadow.json")
status <- system2(file.path(R.home("bin"), "Rscript"),
  c(
    shQuote(file.path(root, "packages/r/conformance/run.R")), "--root", shQuote(root),
    "--out", shQuote(report), "--rules", "g36.mzvav.fc01"
  ),
  env = paste0("R_PROFILE_USER=", shQuote(profile)),
  stdout = FALSE, stderr = FALSE
)
stopifnot(status == 0L, file.exists(report), file.exists(loaded), !file.exists(sentinel))
# No embedded manifest is also a hard error before a report can be emitted.
manifest <- system.file("source-manifest.json", package = "openbuildinganalytics", mustWork = TRUE)
bytes <- readBin(manifest, "raw", file.info(manifest)$size)
unlink(manifest)
report <- file.path(temporary, "missing-must-not-exist.json")
status <- suppressWarnings(system2(file.path(R.home("bin"), "Rscript"),
  c(
    shQuote(file.path(root, "packages/r/conformance/run.R")), "--root",
    shQuote(root), "--out", shQuote(report)
  ),
  stdout = FALSE, stderr = FALSE
))
writeBin(bytes, manifest)
stopifnot(status != 0L, !file.exists(report))
unlink(temporary, recursive = TRUE)
cat("Installed R provenance: 8 mismatches rejected; identical CLI and startup shadows checked\n")
