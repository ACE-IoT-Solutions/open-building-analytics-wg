# Installed public API and independently pinned rich expectations; no recurrence.
vpacc_read <- function(path, namespace) {
  bytes <- readBin(path, "raw", n = file.info(path)$size)
  base::get(".oba_vp_json_parse", envir = namespace, inherits = FALSE)(bytes)
}

vpacc_same <- function(actual, expected, namespace) {
  token <- inherits(expected, "oba_vp_number_token")
  real <- base::get(".oba_vp_real", envir = namespace, inherits = FALSE)
  if (token) {
    expected <- base::get(".oba_vp_number", envir = namespace, inherits = FALSE)(expected, TRUE)
    return(real(actual) && is.finite(actual) && is.finite(expected) &&
      identical(writeBin(as.double(actual), raw(), size = 8L, endian = "big"),
                writeBin(expected, raw(), size = 8L, endian = "big")))
  }
  if (is.null(actual) || is.null(expected)) return(is.null(actual) && is.null(expected))
  lookup <- function(name) base::get(name, envir = namespace, inherits = FALSE)
  wire_string <- lookup(".oba_vp_wire_string")
  if (wire_string(actual) || wire_string(expected)) {
    string <- lookup(".oba_vp_string")
    return(string(actual, TRUE) && string(expected, TRUE) &&
      lookup(".oba_vp_text_equal")(actual, expected))
  }
  if (is.list(expected)) {
    if (!is.list(actual)) return(FALSE)
    kind <- function(value) {
      if (lookup(".oba_vp_wire_object")(value) || inherits(value, "oba_vp_json_object")) return("object")
      if (inherits(value, "oba_vp_json_array")) return("array")
      if (!is.null(names(value))) "object" else "array"
    }
    if (!identical(kind(actual), kind(expected))) return(FALSE)
    if (kind(expected) == "object") {
      keys <- lookup(".oba_vp_key_list")(expected, TRUE)
      actual_keys <- lookup(".oba_vp_key_list")(actual, TRUE)
      if (length(keys) != length(actual_keys)) return(FALSE)
      if ((!lookup(".oba_vp_wire_object")(actual) &&
           (anyNA(names(actual)) || anyDuplicated(names(actual))))) return(FALSE)
      get <- lookup(".oba_vp_get")
      has <- lookup(".oba_vp_has")
      return(all(vapply(keys, function(key) {
        has(actual, key, TRUE) && vpacc_same(get(actual, key, TRUE), get(expected, key, TRUE), namespace)
      }, FALSE)))
    }
    if (!is.null(names(actual)) || length(actual) != length(expected)) return(FALSE)
    return(all(vapply(seq_along(expected), function(i) vpacc_same(actual[[i]], expected[[i]], namespace), FALSE)))
  }
  identical(actual, expected)
}

vpacc_conformance <- function(root, id, namespace) {
  lookup <- function(name) base::get(name, envir = namespace, inherits = FALSE)
  lookup(".oba_vp_admission")(id)
  ledger_path <- file.path(root, "docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json")
  if (digest::digest(file = ledger_path, algo = "sha256") !=
      "5c6189965d2cb86e7c61ff8304162913b16689ea290239c5e73bc5100c967650") {
    stop("VPACC rich hand ledger checksum mismatch")
  }
  ledger <- jsonlite::fromJSON(ledger_path, simplifyVector = FALSE)
  if (length(ledger) != 73L || anyDuplicated(vapply(ledger, `[[`, "", "case"))) {
    stop("VPACC hand membership differs from frozen 73 histories")
  }
  results <- list()
  for (record in ledger) {
    case_path <- file.path(root, record$sourceCase)
    case <- vpacc_read(case_path, namespace)
    if (!identical(case$vpaccBinding$channel, id)) next
    expected_path <- file.path(root, record$richExpected)
    if (digest::digest(file = expected_path, algo = "sha256") != record$richExpectedSha256) {
      stop("VPACC rich expected checksum mismatch")
    }
    expected <- vpacc_read(expected_path, namespace)
    folder <- dirname(case_path)
    actual <- tryCatch({
      # Admission's metadata phases still own errors before deferred CSV access.
      floor <- lookup(".oba_vp_params")(case$params, TRUE)
      registry <- lookup(".oba_vp_registry")(id)
      common <- lookup(".oba_vp_common")(case$vpaccBinding, id, registry, TRUE)
      if (common$available) {
        if (id == "vpacc.reheat-differential") lookup(".oba_vp_thermal_pair")(case$vpaccBinding, TRUE)
        lookup(".oba_vp_roles")(case$vpaccBinding, registry, TRUE)
        lookup(".oba_vp_calibration")(case$vpaccBinding, id, registry, common, TRUE)
      }
      selector <- case[["typedInput", exact = TRUE]]
      frame <- if (!common$available) NULL else if (!is.null(selector))
        vpacc_read(file.path(folder, selector$path), namespace) else lookup(".oba_vp_csv")(file.path(folder, "input.csv"))
      request <- list(frame = frame, params = case$params, vpaccBinding = case$vpaccBinding)
      text <- lookup("oba_run_vpacc_json")(id, lookup(".oba_vp_json_write")(request, TRUE))
      decoded <- lookup(".oba_vp_json_parse")(text)
      # Keep the comparison's actual numbers as binary64 and JSON kinds intact.
      convert <- function(value) {
        if (inherits(value, "oba_vp_number_token")) return(lookup(".oba_vp_number")(value, TRUE))
        if (lookup(".oba_vp_wire_string")(value)) return(value)
        if (lookup(".oba_vp_wire_object")(value)) {
          return(lookup(".oba_vp_map")(lookup(".oba_vp_key_list")(value, TRUE),
            lapply(lookup(".oba_vp_map_values")(value, TRUE), convert)))
        }
        if (is.list(value)) {
          out <- lapply(value, convert)
          attributes(out) <- attributes(value)
          return(out)
        }
        value
      }
      convert(decoded)
    }, oba_vpacc_error = function(error) {
      list(policyId = lookup(".oba_vp_policy")(), error = list(code = error$code, path = error$path))
    })
    pass <- vpacc_same(actual, expected, namespace)
    results[[length(results) + 1L]] <- list(
      ruleId = id, caseId = case$id, level = 2L, pass = pass,
      differences = I(if (pass) character() else "full rich VPACC output differs"),
      implementationVersion = as.character(packageVersion("openbuildinganalytics")), runtimeVersion = R.version.string
    )
  }
  if (!length(results)) stop("VPACC hand ledger has no selected histories")
  results
}
