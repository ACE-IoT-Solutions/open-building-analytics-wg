args <- commandArgs(TRUE)

root <- if (length(args)) args[1] else "/oba"

installed_mode <- "--installed" %in% args

if (installed_mode) {
  namespace <- asNamespace("openbuildinganalytics")
  (
    base::get(
      ".oba_source_assert_cli",
      namespace,
      inherits = FALSE
    )
  )(root, "packages/r/conformance/openfdd-diagnostics.R")
} else {
  namespace <- new.env(parent = globalenv())
  for (
    path in list.files(
      file.path(root, "packages/r/R"),
      pattern = "^openfdd_profile.*[.]R$",
      full.names = TRUE
    )
  ) {
    sys.source(path, namespace)
  }
}

controls <- file.path(root, "packages/r/tests/testthat/fixtures/openfdd-diagnostics")

results <- list()

for (path in list.files(controls, pattern = "[.]json$", full.names = TRUE)) {
  control <- jsonlite::fromJSON(path, simplifyVector = FALSE)
  frame <- data.frame(timestamp_utc = unlist(control$timestamps), stringsAsFactors = FALSE)
  for (name in names(control$columns)) {
    frame[[name]] <- vapply(
      control$columns[[name]],
      function(value) {
        if (is.null(value)) {
          NA_real_
        } else {
          as.double(value)
        }
      },
      0
    )
  }
  actual <- namespace$.oba_source_with_diagnostics(
    paste0("openfdd.", control$rule),
    frame,
    control$params,
    root
  )
  differences <- character()
  for (key in names(control$assertions)) {
    expected <- control$assertions[[key]]
    observed <- if (startsWith(key, "wireInput.")) {
      actual$diagnostics[[paste0("wire.", substring(key, 11))]]
    } else if (startsWith(key, "effectiveOperand.")) {
      actual$diagnostics[[paste0("effective.", substring(key, 18))]]
    } else if (startsWith(key, "operandProvenance.")) {
      actual$sourceExecution$operandProvenance[[substring(key, 19)]]
    } else if (startsWith(key, "wireParameter.")) {
      actual$sourceExecution$wireParameters[[substring(key, 15)]]$value
    } else if (startsWith(key, "parameterLiteral.")) {
      value <- actual$sourceExecution$wireParameters[[substring(key, 18)]]
      list(text = value$literalText, kind = value$literalKind)
    } else if (key == "confirmationLiteral") {
      list(
        text = actual$sourceExecution$confirmationThreshold$literalText,
        kind = actual$sourceExecution$confirmationThreshold$literalKind
      )
    } else if (key == "heldTotalsMicroseconds") {
      actual$sourceExecution$heldTotalsMicroseconds
    } else if (
      key %in% c(
        "noRunProof",
        "insufficientRunningSamples",
        "runningSamples",
        "sampleCount"
      )
    ) {
      actual$sourceExecution$suppression[[key]]
    } else if (key %in% c("explicitCanonicalOverrideKeys", "explicitWireOverrideKeys")) {
      actual$sourceExecution[[key]]
    } else {
      actual$diagnostics[[key]]
    }
    canonical <- function(value) {
      jsonlite::toJSON(
        value,
        auto_unbox = TRUE,
        null = "null",
        na = "null",
        digits = I(17)
      )
    }
    if (!identical(canonical(observed), canonical(expected))) {
      differences <- c(differences, key)
    }
  }
  results[[control$id]] <- list(
    pass = !length(differences),
    differences = I(differences),
    actual = actual
  )
  if (length(differences)) {
    message(control$id, ": ", paste(differences, collapse = ","))
  }
}

passed <- sum(vapply(results, `[[`, FALSE, "pass"))

cat("Native R hand diagnostic controls: ", passed, "/", length(results), "\n", sep = "")

jsonlite::write_json(
  results,
  file.path(root, "source-diagnostics.json"),
  auto_unbox = TRUE,
  null = "null",
  na = "null",
  digits = I(17)
)

if (installed_mode) {
  (base::get(".oba_source_assert_cli", namespace, inherits = FALSE))(
    root,
    "packages/r/conformance/openfdd-diagnostics.R"
  )
}

if (passed != 6) quit(status = 1)
