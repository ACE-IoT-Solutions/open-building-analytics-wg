suppressPackageStartupMessages(library(openbuildinganalytics))
stopifnot(startsWith(find.package("openbuildinganalytics"), "/external-lib/"))
root <- "/oba"
stopifnot(length(oba_catalog()) == 112L, length(oba_rules()) == 31L)
namespace <- asNamespace("openbuildinganalytics")
get(".oba_assert_package", namespace, inherits = FALSE)(root)
manifest <- system.file("source-manifest.json", package = "openbuildinganalytics", mustWork = TRUE)
bytes <- function(path) readBin(path, "raw", file.info(path)$size)
stopifnot(identical(bytes(manifest), bytes(file.path(root, "packages/r/inst/source-manifest.json"))))
receipts <- list()
for (id in oba_catalog()) {
  installed <- system.file("cards", paste0(id, ".json"), package = "openbuildinganalytics", mustWork = TRUE)
  card <- oba_describe(id)
  canonical <- list.files(file.path(root, "rules"), pattern = "^card[.]yaml$", recursive = TRUE, full.names = TRUE)
  canonical <- canonical[vapply(canonical, function(p) jsonlite::fromJSON(p)$id == id, FALSE)]
  stopifnot(length(canonical) == 1L, identical(bytes(installed), bytes(canonical)))
  stopifnot(identical(card, jsonlite::fromJSON(canonical, simplifyVector = FALSE)))
  receipts[[id]] <- digest::digest(bytes(installed), "sha256", serialize = FALSE)
}
for (id in paste0("openfdd.", c("reset-1", "trim-1"))) {
  card <- oba_describe(id)
  stopifnot(identical(card$implementations$r$status, "not_implemented"))
  stopifnot(identical(card$implementations$python$status, "implemented"))
  stopifnot(identical(card$implementations$rust$status, "implemented"))
  stopifnot(!get(".oba_r_admitted", namespace, inherits = FALSE)(card))
  rejected <- tryCatch({ oba_run(id, stop("poisoned frame evaluated")); FALSE },
    oba_not_implemented = function(e) TRUE)
  stopifnot(rejected)
}
source(file.path(root, "packages/r/conformance/digest.R"))
jsonlite::write_json(list(
  runtime = R.version.string, installedPackage = find.package("openbuildinganalytics"),
  metadataCards = length(oba_catalog()), actualNativeRules = length(oba_rules()),
  cards = receipts, sourceManifestSha256 = digest::digest(bytes(manifest), "sha256", serialize = FALSE),
  corpusDigest = corpus_digest(root)
), "/proof/external-catalog.json", auto_unbox = TRUE, pretty = TRUE)
cat("External sdist install:112 exact descriptions and raw cards;2 RESET/TRIM cards;R still unavailable;manifest exact\n")
