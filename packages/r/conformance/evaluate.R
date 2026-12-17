#!/usr/bin/env Rscript
# Installed public API transport only; never computes a predicate or expected result.
args <- commandArgs(TRUE)
option <- function(name, default = NULL) {
  index <- match(name, args)
  if (is.na(index)) {
    return(default)
  }
  if (index == length(args)) stop(paste("missing value", name))
  args[index + 1]
}
root <- normalizePath(option("--root", "."), mustWork = TRUE)
out <- option("--out")
rule <- option("--rule")
input <- option("--input")
if (is.null(out) || is.null(rule) || is.null(input)) stop("--rule --input --out required")
apar_selector <- startsWith(rule, "apar.")
vpacc_selector <- startsWith(rule, "vpacc.")
aircx_selector <- startsWith(rule, "aircx.")
economizer_selector <- startsWith(rule, "openfdd.econ-")
schedule_selector <- startsWith(rule, "openfdd.sched-") || rule == "openfdd.short-cycle"
reset_selector <- rule %in% c("openfdd.reset-1", "openfdd.trim-1")
if (!apar_selector && !vpacc_selector && !aircx_selector && !economizer_selector &&
      !schedule_selector && !reset_selector && file.exists(out)) {
  unlink(out)
}
namespace <- asNamespace("openbuildinganalytics")
lookup <- function(name) base::get(name, envir = namespace, inherits = FALSE)
lookup(".oba_source_assert_cli")(root, "packages/r/conformance/evaluate.R")
if (schedule_selector || reset_selector) {
  lookup(".oba_sr_admission")(rule, schedule_selector)
  if ("--streaming" %in% args || "--diagnostics" %in% args) {
    lookup(".oba_sr_generic")(rule, schedule_selector)
  }
  if (file.exists(out)) stop("refusing an existing source-profile result")
  if (!is.null(option("--params"))) {
    stop("Source-profile parameters belong in the complete JSON request")
  }
  public <- lookup(if (schedule_selector) {
    "oba_run_schedule_runtime_json"
  } else {
    "oba_run_reset_trim_json"
  })
  actual <- public(rule, readBin(input, "raw", file.info(input)$size))
  lookup(".oba_source_assert_cli")(root, "packages/r/conformance/evaluate.R")
  connection <- file(out, open = "wx", encoding = "UTF-8")
  tryCatch(writeLines(actual, connection, useBytes = TRUE), finally = close(connection))
  quit(status = 0L)
}
if (economizer_selector) {
  lookup(".oba_econ_admission")(rule)
  if ("--streaming" %in% args || "--diagnostics" %in% args) lookup(".oba_econ_generic")(rule)
  if (file.exists(out)) stop("refusing an existing economizer result")
  if (!is.null(option("--params"))) stop("Economizer configuration belongs in the JSON request")
  actual <- lookup("oba_run_economizer_json")(rule, readBin(input, "raw", file.info(input)$size))
  lookup(".oba_source_assert_cli")(root, "packages/r/conformance/evaluate.R")
  connection <- file(out, open = "wx", encoding = "UTF-8")
  tryCatch(writeLines(actual, connection, useBytes = TRUE), finally = close(connection))
  quit(status = 0L)
}
if (aircx_selector) {
  lookup(".oba_ac_admission")(rule)
  if ("--streaming" %in% args || "--diagnostics" %in% args) lookup(".oba_ac_generic")(rule)
  if (file.exists(out)) stop("refusing an existing AIRCx result")
  if (!is.null(option("--params"))) {
    stop("AIRCx parameters belong in the complete JSON request")
  }
  request <- readBin(input, "raw", n = file.info(input)$size)
  actual <- lookup("oba_run_aircx_json")(rule, request)
  lookup(".oba_source_assert_cli")(root, "packages/r/conformance/evaluate.R")
  connection <- file(out, open = "wx", encoding = "UTF-8")
  tryCatch(writeLines(actual, connection, useBytes = TRUE), finally = close(connection))
  quit(status = 0L)
}
card <- lookup("oba_describe")(rule)
source_profile <- !is.null(card$pipeline$profile)
apar <- !is.null(card$pipeline$apar)
capture <- "--diagnostics" %in% args
streaming <- "--streaming" %in% args
if (vpacc_selector) {
  # --input is the complete lexical VPACC request, not canonical CSV. Availability
  # precedes opening it or handling output; the generic routes remain batch_only.
  lookup(".oba_vp_admission")(rule)
  if (streaming) lookup(".oba_vp_generic")(rule)
  if (file.exists(out)) stop("refusing an existing VPACC result")
  if (!is.null(option("--params"))) {
    stop("VPACC params belong in the JSON request")
  }
  request <- readBin(input, "raw", n = file.info(input)$size)
  actual <- lookup("oba_run_vpacc_json")(rule, request)
  lookup(".oba_source_assert_cli")(root, "packages/r/conformance/evaluate.R")
  connection <- file(out, open = "wx", encoding = "UTF-8")
  tryCatch(writeLines(actual, connection, useBytes = TRUE), finally = close(connection))
  quit(status = 0L)
}
if (apar) {
  lookup(".oba_apar_admission")(rule, streaming)
  if (lookup(".oba_apar_output_exists")(out)) {
    lookup(".oba_apar_error")(
      "output_exists", "/out", "refusing to replace an existing APAR result"
    )
  }
}
params_path <- option("--params")
params <- if (is.null(params_path)) {
  list()
} else if (apar) {
  lookup(".oba_apar_read_json")(params_path, "/parameters")
} else {
  jsonlite::fromJSON(params_path, simplifyVector = FALSE)
}
if (apar) {
  binding_path <- option("--apar-binding")
  binding <- if (is.null(binding_path)) NULL else lookup(".oba_apar_read_json")(binding_path)
  contract <- lookup(".oba_apar_contract")(rule, params)
  lookup(".oba_apar_binding")(binding, contract)
  inputs <- lookup(".oba_apar_csv")(input)
  actual <- lookup(".oba_apar_transport_evaluate")(rule, inputs, binding, params, streaming)
  lookup(".oba_source_assert_cli")(root, "packages/r/conformance/evaluate.R")
  lookup(".oba_apar_write_json")(actual, out)
  quit(status = 0L)
}
native <- lookup(if (capture) "oba_run_with_diagnostics" else "oba_run")
if (source_profile && streaming) native(rule, NULL, params, streaming = TRUE)
reader <- lookup(if (source_profile) ".oba_source_csv" else ".oba_csv_frame")
frame <- reader(input)
actual <- native(rule, frame, params, streaming = streaming)
result <- if (source_profile) {
  lookup(".oba_source_public_fields")(actual, capture)
} else {
  list(
    raw = as.list(actual$raw), confirmed = as.list(actual$confirmed),
    summary = attr(actual, "summary"), diagnostics = attr(actual, "diagnostics"),
    timeline = attr(actual, "timeline")
  )
}
lookup(".oba_source_assert_cli")(root, "packages/r/conformance/evaluate.R")
jsonlite::write_json(result, out, auto_unbox = TRUE, null = "null", na = "null", digits = I(17))
