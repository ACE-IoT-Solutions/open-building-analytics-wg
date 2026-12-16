suppressPackageStartupMessages(library(openbuildinganalytics))
stopifnot(startsWith(find.package("openbuildinganalytics"), "/external-lib/"))
root <- "/oba"
stopifnot(length(oba_catalog()) == 110L, length(oba_rules()) == 31L)
namespace <- asNamespace("openbuildinganalytics")
get(".oba_assert_package", namespace, inherits = FALSE)(root)
manifest <- system.file("source-manifest.json", package = "openbuildinganalytics", mustWork = TRUE)
bytes <- function(path) readBin(path, "raw", file.info(path)$size)
stopifnot(identical(bytes(manifest), bytes(file.path(root, "packages/r/inst/source-manifest.json"))))
receipts <- list()
for (slug in c("airflow", "zone-temperature", "reheat-differential")) {
  id <- paste0("vpacc.", slug)
  installed <- system.file("cards", paste0(id, ".json"), package = "openbuildinganalytics", mustWork = TRUE)
  canonical <- file.path(root, "rules/vpacc", slug, "card.yaml")
  stopifnot(identical(bytes(installed), bytes(canonical)))
  card <- oba_describe(id)
  stopifnot(identical(card$implementations$r$status, "not_implemented"))
  stopifnot(identical(card$implementations$python$status, "implemented"))
  stopifnot(identical(card$implementations$rust$status, "implemented"))
  stopifnot(!get(".oba_r_admitted", namespace, inherits = FALSE)(card))
  receipts[[id]] <- list(path = installed, sha256 = digest::digest(bytes(installed), "sha256", serialize = FALSE))
}
source(file.path(root, "packages/r/conformance/digest.R"))
jsonlite::write_json(list(
  runtime = R.version.string, installedPackage = find.package("openbuildinganalytics"),
  metadataCards = length(oba_catalog()), actualNativeRules = length(oba_rules()),
  vpacc = receipts, sourceManifestSha256 = digest::digest(bytes(manifest), "sha256", serialize = FALSE),
  corpusDigest = corpus_digest(root)
), "/proof/external-catalog.json", auto_unbox = TRUE, pretty = TRUE)
cat("External sdist install:110 metadata cards;3 exact VPACC cards;R still unavailable;manifest exact\n")
