.oba_sha <- function(bytes) {
  digest::digest(bytes, algo = "sha256", serialize = FALSE)
}

.oba_function_sha <- function(arguments, expression) {
  text <- paste(c(
    deparse(arguments, width.cutoff = 500L, control = c("keepNA", "keepInteger", "niceNames")),
    deparse(expression, width.cutoff = 500L, control = c("keepNA", "keepInteger", "niceNames"))
  ), collapse = "\n")
  .oba_sha(charToRaw(text))
}

.oba_source_manifest <- function(root) {
  package <- file.path(root, "packages/r")
  runtime <- sort(
    list.files(file.path(package, "R"), pattern = "[.]R$", full.names = TRUE),
    method = "radix"
  )
  helpers <- unlist(lapply(c("conformance", "tools"), function(folder) {
    list.files(file.path(package, folder), pattern = "[.](R|py)$",
               full.names = TRUE, recursive = TRUE)
  }), use.names = FALSE)
  snapshot <- file.path(package, "conformance/_generated/source-profile-fixtures.json")
  if (file.exists(file.path(package, "R/schedule-reset-api.R"))) {
    if (!file.exists(snapshot) || digest::digest(file = snapshot, algo = "sha256") !=
          "d9646a2bacef9f1013ae66ebe42d40899c9525108ac220a6f47241ddad2bd53e") {
      stop("R original source-comparison snapshot differs", call. = FALSE)
    }
    helpers <- c(helpers, snapshot)
  }
  packaged <- list.files(file.path(package, "inst/cards"), pattern = "[.]json$", full.names = TRUE)
  available <- list.files(file.path(root, "rules"),
    pattern = "^card[.]yaml$",
    full.names = TRUE, recursive = TRUE
  )
  card_id <- function(path) jsonlite::fromJSON(path, simplifyVector = FALSE)$id
  ids <- vapply(available, card_id, "")
  wanted <- vapply(packaged, card_id, "")
  if (!length(wanted) || anyDuplicated(ids) || anyDuplicated(wanted) || !setequal(wanted, ids)) {
    stop("packaged R cards must resolve uniquely to canonical source", call. = FALSE)
  }
  cards <- available[match(wanted, ids)]
  resources <- character()
  if (file.exists(file.path(package, "R/aircx-api.R"))) {
    asset_root <- file.path(package, "inst/aircx")
    asset_manifest <- file.path(asset_root, "_generated/manifest.json")
    if (!file.exists(asset_manifest)) stop("missing R AIRCx resource manifest", call. = FALSE)
    pins <- jsonlite::fromJSON(asset_manifest, simplifyVector = FALSE)
    resources <- list.files(asset_root, full.names = TRUE, recursive = TRUE)
    expected_assets <- c(names(pins$files), "_generated/manifest.json")
    relative_assets <- substring(resources, nchar(asset_root) + 2L)
    if (length(pins$zones) != 598L || !setequal(relative_assets, expected_assets)) {
      stop("incomplete R AIRCx resource closure", call. = FALSE)
    }
  }
  if (file.exists(file.path(package, "R/screening-engine.R"))) {
    directory <- file.path(package, "inst/source-screening")
    manifest <- file.path(directory, "manifest.json")
    pin <- "30ebd6ca1b813d60410eb6ab8089d37ee5bd272dd3bb10c4c89613c0bf0b5ad7"
    if (!file.exists(manifest) || digest::digest(file = manifest, algo = "sha256") != pin) {
      stop("R screening resource manifest differs", call. = FALSE)
    }
    bindings <- jsonlite::fromJSON(manifest, simplifyVector = FALSE)$bindings
    assets <- list.files(directory, full.names = TRUE, recursive = TRUE)
    relative <- substring(assets, nchar(directory) + 2L)
    expected <- c("manifest.json", vapply(bindings, function(x) x$file, ""))
    if (length(assets) != length(expected) || !setequal(relative, expected)) {
      stop("incomplete R screening resource closure", call. = FALSE)
    }
    for (binding in bindings) {
      actual <- digest::digest(file = file.path(directory, binding$file), algo = "sha256")
      if (!identical(actual, binding$sha256)) stop("R screening resource differs", call. = FALSE)
    }
    resources <- c(resources, assets)
  }
  if (file.exists(file.path(package, "R/economizer-engine.R"))) {
    directory <- file.path(package, "inst/economizer")
    manifest <- file.path(directory, "manifest.json")
    pin <- "17939f06555d5d6fc1497ae1802c8837abbf7b418ef30faf5a819319b4206c9f"
    if (!file.exists(manifest) || digest::digest(file = manifest, algo = "sha256") != pin) {
      stop("R economizer resource manifest differs", call. = FALSE)
    }
    pins <- jsonlite::fromJSON(manifest, simplifyVector = FALSE)$files
    assets <- list.files(directory, full.names = TRUE, recursive = TRUE)
    if (!setequal(substring(assets, nchar(directory) + 2L), c("manifest.json", names(pins)))) {
      stop("incomplete R economizer resource closure", call. = FALSE)
    }
    for (name in names(pins)) {
      if (!identical(
        digest::digest(file = file.path(directory, name), algo = "sha256"), pins[[name]]
      )) {
        stop("R economizer resource differs", call. = FALSE)
      }
    }
    resources <- c(resources, assets)
  }
  if (file.exists(file.path(package, "R/schedule-reset-api.R"))) {
    directory <- file.path(package, "inst/schedule-reset/_generated")
    manifest <- file.path(directory, "manifest.json")
    pin <- "e83a2b7b5e9b83620b115c3e8564b79e54f776c4f42ce1cd947360bdf999172c"
    if (!file.exists(manifest) || digest::digest(file = manifest, algo = "sha256") != pin) {
      stop("R schedule/RESET metadata manifest differs", call. = FALSE)
    }
    pins <- jsonlite::fromJSON(manifest, simplifyVector = FALSE)$files
    assets <- list.files(directory, full.names = TRUE, recursive = TRUE)
    if (!setequal(substring(assets, nchar(directory) + 2L), c("manifest.json", names(pins)))) {
      stop("incomplete R schedule/RESET metadata closure", call. = FALSE)
    }
    for (name in names(pins)) {
      if (!identical(
        digest::digest(file = file.path(directory, name), algo = "sha256"), pins[[name]]
      )) {
        stop("R schedule/RESET metadata bytes differ", call. = FALSE)
      }
    }
    resources <- c(resources, assets)
  }
  paths <- sort(c(
    runtime, helpers, cards, packaged, resources,
    file.path(package, "inst/openfdd-profile/bindings.json"),
    file.path(package, c("DESCRIPTION", "NAMESPACE"))
  ), method = "radix")
  if (!length(runtime) || any(!file.exists(paths))) stop("incomplete R source tree", call. = FALSE)
  relative <- substring(paths, nchar(root) + 2L)
  files <- stats::setNames(lapply(paths, function(path) {
    .oba_sha(readBin(path, "raw", n = file.info(path)$size))
  }), relative)
  functions <- list()
  for (path in runtime) {
    for (definition in parse(path, keep.source = FALSE)) {
      assignment <- is.call(definition) && identical(definition[[1]], as.name("<-"))
      if (!assignment) next
      value <- definition[[3]]
      valid <- is.symbol(definition[[2]]) && is.call(value) &&
        identical(value[[1]], as.name("function"))
      if (!valid) stop("source provenance requires top-level function definitions", call. = FALSE)
      name <- as.character(definition[[2]])
      if (name %in% names(functions)) stop("duplicate R function definition", call. = FALSE)
      functions[[name]] <- .oba_function_sha(value[[2]], value[[3]])
    }
  }
  functions <- functions[sort(names(functions), method = "radix")]
  list(formatVersion = 1L, files = files, functions = functions)
}

.oba_assert_package <- function(root) {
  root <- normalizePath(root, mustWork = TRUE)
  path <- system.file("source-manifest.json", package = "openbuildinganalytics")
  if (!nzchar(path)) stop("installed R package has no source manifest; rebuild it", call. = FALSE)
  installed <- jsonlite::fromJSON(path, simplifyVector = FALSE)
  selected <- .oba_source_manifest(root)
  if (!identical(installed, selected)) {
    stop("installed R package differs from selected source/cards/helpers; rebuild", call. = FALSE)
  }
  namespace <- asNamespace("openbuildinganalytics")
  actual_names <- ls(namespace, all.names = TRUE)
  actual_names <- actual_names[vapply(actual_names, function(name) {
    is.function(get(name, envir = namespace, inherits = FALSE))
  }, FALSE)]
  expected_names <- sort(names(installed$functions), method = "radix")
  if (!identical(sort(actual_names, method = "radix"), expected_names)) {
    stop("installed R function set does not match source manifest", call. = FALSE)
  }

  for (name in names(installed$functions)) {
    if (!exists(name, envir = namespace, inherits = FALSE)) {
      stop("installed R function is absent from source manifest", call. = FALSE)
    }
    value <- get(name, envir = namespace, inherits = FALSE)
    matches <- is.function(value) && identical(environment(value), namespace) &&
      .oba_function_sha(formals(value), body(value)) == installed$functions[[name]]
    if (!matches) stop("installed R function body does not match source manifest", call. = FALSE)
  }
  cards <- grep("^packages/r/inst/cards/", names(installed$files), value = TRUE)
  for (relative in cards) {
    path <- system.file(
      "cards", basename(relative),
      package = "openbuildinganalytics", mustWork = TRUE
    )
    if (.oba_sha(readBin(path, "raw", n = file.info(path)$size)) != installed$files[[relative]]) {
      stop("installed R card does not match source manifest", call. = FALSE)
    }
  }
  resources <- grep(
    "^packages/r/inst/(aircx|source-screening)/", names(installed$files),
    value = TRUE
  )
  for (relative in resources) {
    path <- system.file(sub("^packages/r/inst/", "", relative),
      package = "openbuildinganalytics", mustWork = TRUE
    )
    if (.oba_sha(readBin(path, "raw", n = file.info(path)$size)) != installed$files[[relative]]) {
      stop("installed R resource differs from source manifest", call. = FALSE)
    }
  }
  invisible(installed)
}

.oba_assert_source <- function(root) {
  installed <- .oba_assert_package(root)
  files <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
  if (length(files) != 1L) stop("conformance requires an executing Rscript file", call. = FALSE)
  executing <- normalizePath(sub("^--file=", "", files), mustWork = TRUE)
  actual <- .oba_sha(readBin(executing, "raw", n = file.info(executing)$size))
  expected <- installed$files[["packages/r/conformance/run.R"]]
  if (!identical(actual, expected)) {
    stop("executing R CLI differs from source manifest", call. = FALSE)
  }
  invisible(TRUE)
}
