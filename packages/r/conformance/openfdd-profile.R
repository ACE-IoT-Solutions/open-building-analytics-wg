args <- commandArgs(trailingOnly = TRUE)

option <- function(name, default = NULL) {
  index <- match(name, args)
  if (is.na(index)) {
    return(default)
  }
  if (index == length(args)) {
    stop(paste("missing value", name))
  }
  args[index + 1]
}

root <- normalizePath(option("--root", "."), mustWork = TRUE)

out <- option("--out")

if (is.null(out)) stop("--out required")

source_mode <- "--source" %in% args

if (source_mode) {
  namespace <- new.env(parent = globalenv())
  paths <- list.files(
    file.path(root, "packages/r/R"),
    pattern = "^openfdd_profile.*[.]R$",
    full.names = TRUE
  )
  for (path in paths) sys.source(path, envir = namespace)
} else {
  namespace <- asNamespace("openbuildinganalytics")
  (
    base::get(
      ".oba_source_assert_cli",
      envir = namespace,
      inherits = FALSE
    )
  )(root, "packages/r/conformance/openfdd-profile.R")
}

native <- base::get(
  if ("--diagnostics" %in% args) ".oba_source_with_diagnostics" else ".oba_source_run",
  envir = namespace,
  inherits = FALSE
)

load_csv <- base::get(".oba_source_csv", envir = namespace, inherits = FALSE)

registry <- (base::get(".oba_source_registry", envir = namespace, inherits = FALSE))(root)

validate_card <- base::get(".oba_source_card", envir = namespace, inherits = FALSE)

load <- function(path) jsonlite::fromJSON(path, simplifyVector = FALSE)

fingerprint <- base::get(".oba_source_corpus_fingerprint", envir = namespace, inherits = FALSE)
initial <- fingerprint(root)

selected <- option("--rules", "openfdd.*")

selected_profiles <- Filter(function(profile) grepl(utils::glob2rx(selected), profile$cardId), registry$rules)
if (!length(selected_profiles)) stop("selector matches no source rules")
results <- list()

identities <- character()

for (profile in registry$rules) {
  if (!grepl(utils::glob2rx(selected), profile$cardId)) {
    next
  }
  directory <- file.path(root, "rules/openfdd", sub("^openfdd[.]", "", profile$cardId))
  card <- load(file.path(directory, "card.yaml"))
  validate_card(card, profile)
  cases <- sort(
    list.files(
      file.path(directory, "vectors"),
      pattern = "^case[.]json$",
      full.names = TRUE,
      recursive = TRUE
    )
  )
  if (!length(cases)) {
    stop("selected rule has no cases")
  }
  for (path in cases) {
    test <- load(path)
    identity <- paste(profile$cardId, test$id, sep = "/")
    if (identity %in% identities) {
      stop("duplicate case identity")
    }
    identities <- c(identities, identity)
    expected <- load(file.path(dirname(path), "expected.json"))
    params <- test$params
    if (!is.null(test$pollSeconds)) {
      params$pollSeconds <- test$pollSeconds
    }
    actual <- native(
      profile$cardId,
      load_csv(file.path(dirname(path), "input.csv")),
      params,
      root
    )
    differences <- character()
    for (field in c("profileId", "raw", "confirmed", "sourceSummary")) {
      if (!identical(actual[[field]], expected[[field]])) {
        differences <- c(differences, field)
      }
    }
    for (field in names(expected$summary)) {
      a <- actual$summary[[field]]
      b <- expected$summary[[field]]
      equal <- if (grepl("Seconds$", field)) {
        identical(as.double(a), as.double(b))
      } else {
        identical(a, b)
      }
      if (!equal) {
        differences <- c(differences, paste0("summary.", field))
      }
    }
    results[[length(results) + 1]] <- list(
      ruleId = profile$cardId,
      caseId = test$id,
      pass = !length(differences),
      differences = I(differences),
      actual = actual
    )
    if (length(differences)) {
      message(identity, ": ", paste(differences, collapse = ","))
    }
  }
  cat(profile$cardId, "complete\n")
}

if (!identical(initial, fingerprint(root))) {
  stop("source corpus membership or bytes changed during run")
}

if (!source_mode) {
  (base::get(".oba_source_assert_cli", envir = namespace, inherits = FALSE))(
    root,
    "packages/r/conformance/openfdd-profile.R"
  )
}

passed <- sum(vapply(results, `[[`, FALSE, "pass"))

report <- list(
  profileId = registry$id,
  runtime = R.version.string,
  sourceMode = source_mode,
  caseCount = length(results),
  passed = passed,
  results = results
)

jsonlite::write_json(report, out, auto_unbox = TRUE, null = "null", na = "null", digits = I(17))

cat("Native R source profile: ", passed, "/", length(results), "\n", sep = "")

if (!length(results) || passed != length(results)) quit(status = 1)
