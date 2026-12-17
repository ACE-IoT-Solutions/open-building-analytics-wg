.oba_ac_manifest <- function() {
  path <- system.file("aircx", "_generated", "manifest.json", package = "openbuildinganalytics")
  if (!nzchar(path) || digest::digest(file = path, algo = "sha256") !=
        "6c855b76440b37d39808ee6a711d3a1946648bae1387e020934724fe39fe7028") {
    stop("R AIRCx resource manifest custody mismatch")
  }
  jsonlite::fromJSON(path, simplifyVector = FALSE)
}

.oba_ac_asset <- function(name, manifest) {
  pin <- manifest$files[[name, exact = TRUE]]
  if (is.null(pin)) stop("Unknown owned R AIRCx resource")
  path <- system.file("aircx", name, package = "openbuildinganalytics", mustWork = TRUE)
  if (file.info(path)$size != pin$bytes || digest::digest(file = path, algo = "sha256") !=
        pin$sha256) {
    stop("R AIRCx resource byte custody mismatch")
  }
  readBin(path, "raw", n = file.info(path)$size)
}

.oba_ac_data <- function() {
  manifest <- .oba_ac_manifest()
  list(
    manifest = manifest,
    conditions = jsonlite::fromJSON(
      rawToChar(.oba_ac_asset(
        "_generated/conditions.json",
        manifest
      )),
      simplifyVector = FALSE
    ),
    parameters = jsonlite::fromJSON(
      rawToChar(.oba_ac_asset(
        "_generated/parameters.json",
        manifest
      )),
      simplifyVector = FALSE
    )
  )
}

.oba_ac_zone <- function(value, lexical, data, path) {
  key <- .oba_ac_character(value, lexical, ascii = TRUE)
  if (is.null(key) || !key %in% unlist(data$manifest$zones, use.names = FALSE)) {
    .oba_ac_error("unsupported_clock", path)
  }
  zone <- .oba_ac_tzif(.oba_ac_asset(paste0("tzif/", key), data$manifest))
  zone$name <- key
  zone
}
