corpus_digest <- function(root) {
  files <- function(path) list.files(path, recursive = TRUE, full.names = TRUE, all.files = TRUE)
  paths <- files(file.path(root, "spec"))
  cards <- files(file.path(root, "rules"))
  cards <- cards[basename(cards) == "card.yaml"]
  for (card in cards) {
    paths <- c(
      paths, card, files(file.path(dirname(card), "vectors")),
      files(file.path(dirname(card), "native-vectors"))
    )
  }
  paths <- c(paths, file.path(root, c(
    "conformance/provenance.py", "conformance/results.schema.json"
  )))
  common_aircx <- file.path(root, "conformance/aircx.py")
  if (file.exists(common_aircx)) paths <- c(paths, common_aircx)
  common_economizer <- file.path(root, "conformance/economizer.py")
  if (file.exists(common_economizer)) paths <- c(paths, common_economizer)
  common_reset_trim <- file.path(root, "conformance/reset_trim.py")
  if (file.exists(common_reset_trim)) paths <- c(paths, common_reset_trim)
  common_vpacc <- file.path(root, "conformance/vpacc.py")
  if (file.exists(common_vpacc)) paths <- c(paths, common_vpacc)
  inventory <- file.path(root, "conformance/schedule_runtime_authority.json")
  if (!file.exists(inventory)) stop("Missing shared schedule authority context")
  pins <- jsonlite::fromJSON(inventory, simplifyVector = FALSE)
  if (
    digest::digest(file = inventory, algo = "sha256") !=
      "8b7ac80b6180bd2283f142be5d03fb661dbf3ad1fa49b326064b0e23b2f628be"
  ) {
    stop("Schedule authority inventory checksum mismatch")
  }
  for (name in names(pins)) {
    path <- file.path(root, name)
    if (!file.exists(path) || digest::digest(file = path, algo = "sha256") != pins[[name]]) {
      stop(paste("Schedule authority checksum mismatch:", name))
    }
  }
  paths <- c(
    paths, inventory, file.path(root, names(pins)),
    file.path(root, "conformance/schedule_runtime.py")
  )
  if (!file.exists(tail(paths, 1))) stop("Missing shared schedule authority helper")
  for (name in c("vpacc-rich-hand-contracts", "vpacc-rich-supplement")) {
    directory <- file.path(root, "docs/evidence", name, "_generated")
    if (dir.exists(directory)) {
      entries <- files(directory)
      paths <- c(paths, entries[grepl("[.]json$", entries)])
    }
  }
  package <- files(file.path(root, "packages/r"))
  package <- package[grepl("[.](py|sql|rs|R|r|axon|fan|xeto|mo|cxf|toml)$", package)]
  package <- package[!grepl(
    "/(target|node_modules|__pycache__|[.]venv|build|dist|[.]Rcheck|pkg|data)/", package
  )]
  source_binding <- file.path(root, "packages/r/inst/openfdd-profile/bindings.json")
  if (file.exists(source_binding)) paths <- c(paths, source_binding)
  screening <- file.path(root, "packages/r/inst/source-screening")
  paths <- c(paths, list.files(screening, pattern = "[.]json$", full.names = TRUE))
  economizer <- file.path(root, "packages/r/inst/economizer")
  paths <- c(paths, list.files(economizer, pattern = "[.]json$", full.names = TRUE))
  schedule_reset <- file.path(root, "packages/r/inst/schedule-reset")
  paths <- c(paths, list.files(schedule_reset,
    pattern = "[.]json$", full.names = TRUE,
    recursive = TRUE
  ))
  snapshot <- file.path(root, "packages/r/conformance/_generated/source-profile-fixtures.json")
  if (file.exists(snapshot)) paths <- c(paths, snapshot)
  source(file.path(root, "packages/r/conformance/unitary-authority.R"), local = TRUE)
  paths <- c(paths, package, unitary_authority_paths(root))
  paths <- paths[!grepl("/__pycache__/", paths)]
  paths <- unique(paths[file.exists(paths) & !dir.exists(paths)])
  # Match Python pathlib / Rust Path ordering by components: tests/testthat/
  # sorts before tests/testthat.R, despite the flat string dot/slash order.
  parts <- strsplit(paths, "/", fixed = TRUE)
  columns <- lapply(seq_len(max(lengths(parts))), function(index) {
    vapply(parts, function(path) if (length(path) >= index) path[index] else "", "")
  })
  paths <- paths[do.call(order, c(columns, list(method = "radix")))]
  pieces <- lapply(paths, function(path) {
    relative <- substring(path, nchar(root) + 2L)
    c(charToRaw(relative), as.raw(0), readBin(path, "raw", n = file.info(path)$size), as.raw(0))
  })
  digest::digest(do.call(c, pieces), algo = "sha256", serialize = FALSE)
}
