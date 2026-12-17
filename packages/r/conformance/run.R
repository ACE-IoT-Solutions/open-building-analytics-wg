#!/usr/bin/env Rscript
suppressPackageStartupMessages(library(openbuildinganalytics))
args <- commandArgs(trailingOnly = TRUE)
option <- function(name, default = NULL) {
  index <- match(name, args)
  if (is.na(index)) {
    return(default)
  }
  if (index == length(args)) stop(paste("missing value for", name))
  args[index + 1L]
}
root <- normalizePath(option("--root", "."), mustWork = TRUE)
out <- option("--out")
if (is.null(out)) stop("--out is required")
diagnostics_out <- option("--diagnostics-out")
if (!is.null(diagnostics_out) && identical(
  normalizePath(out, mustWork = FALSE), normalizePath(diagnostics_out, mustWork = FALSE)
)) {
  stop("--out and --diagnostics-out must use different paths")
}
if (file.exists(out)) unlink(out)
namespace <- asNamespace("openbuildinganalytics")
if (!exists(".oba_assert_source", envir = namespace, inherits = FALSE)) {
  stop("installed R package lacks source provenance; rebuild it")
}
base::get(".oba_assert_source", envir = namespace, inherits = FALSE)(root)
source(file.path(root, "packages/r/conformance/digest.R"))
initial_digest <- corpus_digest(root)

native_rules <- base::get("oba_rules", envir = namespace, inherits = FALSE)
native_run <- base::get("oba_run", envir = namespace, inherits = FALSE)
pattern <- utils::glob2rx(option("--rules", "*"))
native_catalog <- base::get("oba_catalog", envir = namespace, inherits = FALSE)
native_describe <- base::get("oba_describe", envir = namespace, inherits = FALSE)
native_admitted <- base::get(".oba_r_admitted", envir = namespace, inherits = FALSE)
selected <- native_catalog()[grepl(pattern, native_catalog())]
if (!length(selected)) stop("not_implemented: selector matches no catalog card")
claimed <- selected[vapply(selected, function(id) {
  native_admitted(native_describe(id))
}, FALSE)]
if (length(setdiff(claimed, native_rules()))) {
  stop("not_implemented: claimed R capability lacks a native kernel")
}
if (!length(claimed)) stop("not_implemented: selected catalog cards have no native R capability")
ids <- native_rules()[native_rules() %in% claimed]
folders <- stats::setNames(
  c(
    sprintf("g36.mzvav/fc%02d", 1:15), "oba/sensor-flatline", sprintf("openfdd/fc%d", 1:15),
    sprintf("apar/r%02d", 1:28)
  ),
  c(
    sprintf("g36.mzvav.fc%02d", 1:15), "oba.sensor.flatline", sprintf("openfdd.fc%d", 1:15),
    sprintf("apar.r%02d", 1:28)
  )
)
load <- function(path) jsonlite::fromJSON(path, simplifyVector = FALSE)
logical_series <- function(values) {
  vapply(values, function(x) if (is.null(x)) NA else as.logical(x), NA)
}
results <- list()
identities <- character()
screening_actuals <- list()
source(file.path(root, "packages/r/conformance/screening-compare.R"))
source(file.path(root, "packages/r/conformance/screening.R"))
source(file.path(root, "packages/r/conformance/economizer.R"))
source(file.path(root, "packages/r/conformance/vpacc.R"))
source(file.path(root, "packages/r/conformance/aircx-codec.R"))
source(file.path(root, "packages/r/conformance/aircx-authority.R"))
source(file.path(root, "packages/r/conformance/aircx.R"))
source(file.path(root, "packages/r/conformance/source-profiles-compare.R"))
source(file.path(root, "packages/r/conformance/source-profiles.R"))
for (id in ids) {
  if (id %in% c(
    base::get(".oba_sr_ids", namespace, inherits = FALSE)(),
    base::get(".oba_sr_ids", namespace, inherits = FALSE)(FALSE)
  )) {
    batch <- source_profiles_conformance(root, id, namespace)
    keys <- vapply(batch, function(row) paste(row$ruleId, row$caseId, sep = "/"), "")
    if (anyDuplicated(keys) || any(keys %in% identities)) stop("Duplicate source-profile identity")
    identities <- c(identities, keys)
    screening_actuals <- c(screening_actuals, attr(batch, "sourceProfileActuals"))
    attr(batch, "sourceProfileActuals") <- NULL
    results <- c(results, batch)
    next
  }
  if (!is.null(native_describe(id)$pipeline$economizerScreening)) {
    batch <- economizer_conformance(root, id, namespace)
    keys <- vapply(batch, function(row) paste(row$ruleId, row$caseId, sep = "/"), "")
    if (anyDuplicated(keys) || any(keys %in% identities)) stop("Duplicate economizer identity")
    identities <- c(identities, keys)
    screening_actuals <- c(screening_actuals, attr(batch, "economizerActuals"))
    attr(batch, "economizerActuals") <- NULL
    results <- c(results, batch)
    next
  }
  if (!is.null(native_describe(id)$pipeline$sourceScreening)) {
    batch <- screening_conformance(root, id, namespace)
    keys <- vapply(batch, function(row) paste(row$ruleId, row$caseId, sep = "/"), "")
    if (anyDuplicated(keys) || any(keys %in% identities)) {
      stop("duplicate source-screening conformance identity")
    }
    identities <- c(identities, keys)
    screening_actuals <- c(screening_actuals, attr(batch, "screeningActuals"))
    attr(batch, "screeningActuals") <- NULL
    results <- c(results, batch)
    next
  }
  if (!is.null(native_describe(id)$pipeline$aircx)) {
    batch <- aircx_conformance(root, id, namespace)
    keys <- vapply(batch, function(row) paste(row$ruleId, row$caseId, sep = "/"), "")
    if (anyDuplicated(keys) || any(keys %in% identities)) {
      stop("duplicate AIRCx conformance identity")
    }
    identities <- c(identities, keys)
    results <- c(results, batch)
    next
  }
  if (!is.null(native_describe(id)$pipeline$vpacc)) {
    batch <- vpacc_conformance(root, id, namespace)
    keys <- vapply(batch, function(row) paste(row$ruleId, row$caseId, sep = "/"), "")
    if (anyDuplicated(keys) || any(keys %in% identities)) {
      stop("duplicate VPACC conformance case identity")
    }
    identities <- c(identities, keys)
    results <- c(results, batch)
    next
  }
  vector_path <- file.path(root, "rules", folders[[id]], "vectors")
  cases <- sort(list.files(vector_path,
    pattern = "^case.json$", recursive = TRUE, full.names = TRUE
  ))
  for (path in cases) {
    folder <- dirname(path)
    apar <- !is.null(native_describe(id)$pipeline$apar)
    apar_load <- function(path) {
      base::get(".oba_apar_read_json", envir = namespace, inherits = FALSE)(path)
    }
    test <- if (apar) apar_load(path) else load(path)
    identity <- paste(id, test$id, sep = "/")
    if (identity %in% identities) stop("duplicate conformance case identity")
    identities <- c(identities, identity)
    expected <- if (apar) {
      apar_load(file.path(folder, "expected.json"))
    } else {
      load(file.path(folder, "expected.json"))
    }
    source_profile <- !is.null(native_describe(id)$pipeline$profile)
    apar <- !is.null(native_describe(id)$pipeline$apar)
    params <- test$params
    if (source_profile && !is.null(test$pollSeconds)) params$pollSeconds <- test$pollSeconds
    if (apar) {
      contract <- base::get(".oba_apar_contract", envir = namespace)(id, params)
      base::get(".oba_apar_binding", envir = namespace)(test$aparBinding, contract)
      inputs <- base::get(".oba_apar_csv", envir = namespace)(file.path(folder, "input.csv"))
      actual <- base::get(
        ".oba_apar_transport_evaluate",
        envir = namespace
      )(
        id, inputs, test$aparBinding, params
      )
    } else {
      reader <- if (source_profile) ".oba_source_csv" else ".oba_csv_frame"
      data <- base::get(reader, envir = namespace, inherits = FALSE)(
        file.path(folder, "input.csv")
      )
      actual <- native_run(id, data, params)
    }
    differences <- character()
    for (key in c("raw", "confirmed")) {
      if (!identical(actual[[key]], logical_series(expected[[key]]))) {
        differences <- c(differences, key)
      }
    }
    if (source_profile) {
      if (!identical(attr(actual, "profileId"), expected$profileId)) {
        differences <- c(differences, "profileId")
      }
      if (!identical(attr(actual, "sourceSummary"), expected$sourceSummary)) {
        differences <- c(differences, "sourceSummary")
      }
    }
    summary <- if (apar) actual$summary else attr(actual, "summary")
    tolerance <- if (is.null(test$tolerance$absoluteSeconds)) 0 else test$tolerance$absoluteSeconds
    for (key in names(expected$summary)) {
      a <- summary[[key]]
      b <- expected$summary[[key]]
      equal <- if (grepl("Seconds$", key)) isTRUE(abs(a - b) <= tolerance) else identical(a, b)
      if (!equal) differences <- c(differences, paste0("summary.", key))
    }
    results[[length(results) + 1L]] <- list(
      ruleId = id, caseId = test$id, level = 2L,
      pass = !length(differences), differences = I(differences),
      implementationVersion = as.character(packageVersion("openbuildinganalytics")),
      runtimeVersion = R.version.string
    )
    if (length(differences)) message(id, "/", test$id, ": ", paste(differences, collapse = ", "))
  }
}
if (!identical(corpus_digest(root), initial_digest)) stop("R corpus changed during evaluation")
base::get(".oba_assert_source", envir = namespace, inherits = FALSE)(root)
report <- list(language = "r", corpusDigest = initial_digest, results = results)
dir.create(dirname(out), recursive = TRUE, showWarnings = FALSE)
jsonlite::write_json(report, out, auto_unbox = TRUE, pretty = TRUE, null = "null", na = "null")
if (!is.null(diagnostics_out)) {
  dir.create(dirname(diagnostics_out), recursive = TRUE, showWarnings = FALSE)
  jsonlite::write_json(screening_actuals, diagnostics_out,
    auto_unbox = TRUE,
    pretty = TRUE, null = "null", na = "null", digits = NA
  )
}
passed <- sum(vapply(results, `[[`, FALSE, "pass"))
cat(sprintf("R conformance: %d/%d passed\n", passed, length(results)))
if (!length(results) || passed != length(results)) quit(status = 1L)
