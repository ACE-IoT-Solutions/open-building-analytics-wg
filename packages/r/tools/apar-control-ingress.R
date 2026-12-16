apar_control_identifiers <- function(root) {
  data <- apar_control_load(root, "apar-intake/identifier-clarification/controls.json")
  count <- 0L
  contract <- apar_control_lookup(".oba_apar_contract")("apar.r25", list())
  for (case in data$cases) {
    binding <- apar_control_binding()
    if (!is.null(case$suppliedProvenance)) {
      binding$mode$provenance <- apar_control_patch(binding$mode$provenance, case$suppliedProvenance)
    }
    if (!is.null(case$bindingPatch)) binding <- apar_control_patch(binding, case$bindingPatch)
    call <- function() apar_control_lookup(".oba_apar_binding")(binding, contract)
    if (!is.null(case$expectedError)) apar_control_refusal(call, case$expectedError) else call()
    count <- count + 1L
  }
  data <- apar_control_load(root, "apar-native-admission/python-pointer-overlay/pre-fix-hand-probe.json")
  expected <- data$expectedBeforeEvaluation
  params <- list()
  params[["a/b~c"]] <- 1
  apar_control_refusal(function() apar_control_lookup(".oba_apar_contract")("apar.r25", params),
    expected$unknownParameter$code, expected$unknownParameter$path)
  binding <- apar_control_binding()
  binding[["a/b~c"]] <- 1
  apar_control_refusal(function() apar_control_lookup(".oba_apar_binding")(binding, contract),
    expected$unknownBindingField$code, expected$unknownBindingField$path)
  count + 2L
}

apar_control_csv <- function(root) {
  folder <- file.path(root, "docs/evidence/apar-native-admission/python-csv-width-overlay/controls")
  csv <- apar_control_lookup(".oba_apar_csv")
  # The copied probes are pre-fix observations. The original width-correction
  # contract requires a short row refusal, while an explicit null stays unknown.
  apar_control_refusal(function() csv(file.path(folder, "short-row.csv")), "invalid_input", "/rows/0")
  actual <- csv(file.path(folder, "explicit-null.csv"))
  apar_control_equal(actual$columns$equipment_id, list("AHU-A"), "csv/equipment_id")
  apar_control_equal(actual$columns$h, list(NULL), "csv/explicit-null")
  calendar <- csv(file.path(folder, "calendar2300.csv"))
  times <- apar_control_lookup(".oba_apar_clock_transport")(calendar$timestamps)
  apar_control_equal(diff(times)[1], 60.0, "csv/calendar2300")
  3L
}

apar_control_json_kind <- function(value) {
  if (is.null(value)) "null" else if (is.list(value)) attr(value, "oba_json_kind") else
    if (is.logical(value)) "logical" else if (is.character(value)) "string" else "number"
}

apar_control_json_guards <- function(root) {
  data <- apar_control_load(root, "apar-r-native-20261216/transport-guard-controls.json")
  parse <- apar_control_lookup(".oba_apar_parse_json")
  object <- apar_control_lookup(".oba_apar_object")
  count <- 0L
  for (case in data$controls) {
    if (!"jsonText" %in% names(case)) next
    location <- if (is.null(case$location)) "" else case$location
    call <- function() {
      result <- parse(case$jsonText, location)
      if ("location" %in% names(case)) {
        required <- if (location == "") c("classifierId", "commands", "equipmentId", "mode",
          "occupancyColumn", "tolerances", "topology") else character()
        object(result, required, required, location)
      }
      result
    }
    if (!is.null(case$expectedCode)) {
      apar_control_refusal(call, case$expectedCode, case$expectedPath)
    } else {
      actual <- call()
      if (!is.null(case$expectedKind)) {
        apar_control_equal(apar_control_json_kind(actual), case$expectedKind, case$id)
      }
      if (!is.null(case$expectedNumericEvidence)) {
        apar_control_equal(!is.na(apar_control_lookup(".oba_apar_number")(actual)),
          case$expectedNumericEvidence, case$id)
      }
      if (!is.null(case$expectedBinary64Hex)) {
        bits <- paste(sprintf("%02x", as.integer(writeBin(actual, raw(), size = 8L, endian = "big"))),
          collapse = "")
        apar_control_equal(bits, case$expectedBinary64Hex, case$id)
      }
      if (!is.null(case$expectedSerializedToken)) {
        apar_control_equal(apar_control_lookup(".oba_apar_json")(actual), case$expectedSerializedToken, case$id)
      }
      if (!is.null(case$expectedObjectKeys)) {
        apar_control_equal(as.list(names(actual)), case$expectedObjectKeys, case$id)
        bits <- paste(sprintf("%02x", as.integer(writeBin(actual$number, raw(), size = 8L, endian = "big"))),
          collapse = "")
        apar_control_equal(bits, case$expectedNumberBinary64Hex, case$id)
      }
    }
    count <- count + 1L
  }
  guards <- apar_control_load(root, "apar-r-native-20261216/clock-domain-guard-controls.json")
  clock <- apar_control_lookup(".oba_apar_clock_transport")
  for (case in guards$controls) {
    if (!is.null(case$expectedCode)) {
      apar_control_refusal(function() clock(case$timestamps), case$expectedCode, case$expectedPath)
    } else {
      actual <- clock(case$timestamps)
      apar_control_equal(diff(actual)[1] == 60, case$expectedAdmitted60SecondLink, case$id)
    }
    count <- count + 1L
  }
  files <- apar_control_load(root, "apar-r-native-20261216/transport-file-guard-controls.json")
  for (case in files$controls) {
    path <- tempfile(fileext = ".json")
    pairs <- substring(case$utf8Hex, seq.int(1L, nchar(case$utf8Hex), by = 2L),
      seq.int(2L, nchar(case$utf8Hex), by = 2L))
    writeBin(as.raw(strtoi(pairs, base = 16L)), path)
    read <- function() apar_control_lookup(".oba_apar_read_json")(path)
    if (!is.null(case$expectedCode)) {
      apar_control_refusal(read, case$expectedCode, case$expectedPath)
    } else {
      bits <- paste(sprintf("%02x", as.integer(writeBin(read(), raw(), size = 8L, endian = "big"))),
        collapse = "")
      apar_control_equal(bits, case$expectedBinary64Hex, case$id)
    }
    unlink(path)
    count <- count + 1L
  }
  count
}

apar_control_cross_parser <- function(root) {
  data <- apar_control_load(root, "apar-r-native-20261216/cross-parser-zero-controls.json")
  records <- list()
  for (case in data$controls) {
    number <- apar_control_lookup(".oba_apar_parse_json")(case$inputJson)
    token <- apar_control_lookup(".oba_apar_json")(number)
    apar_control_equal(token, case$expectedWriterToken, case$id)
    bits <- paste(sprintf("%02x", as.integer(writeBin(number, raw(), size = 8L, endian = "big"))),
      collapse = "")
    apar_control_equal(bits, case$expectedBinary64Hex, case$id)
    records[[length(records) + 1L]] <- list(id = case$id, token = token)
  }
  records
}

apar_control_unknown_selector <- function(root) {
  data <- apar_control_load(root, "apar-r-native-20261216/unknown-selector-guard-controls.json")
  count <- 0L
  for (case in data$controls) {
    forced <- character()
    payload <- function(name) {
      forced <<- c(forced, name)
      stop(paste("unavailable selector forced payload", name))
    }
    error <- tryCatch(apar_control_lookup("oba_run_apar")(case$selector,
      inputs = payload("inputs"), binding = payload("binding"), params = payload("params"),
      streaming = payload("streaming")), oba_apar_error = identity)
    if (!inherits(error, "oba_apar_error") || !inherits(error, "oba_not_implemented")) {
      stop(paste("selector did not return the declared typed availability condition", case$id))
    }
    apar_control_equal(error$code, case$expectedCode, case$id)
    apar_control_equal(error$path, case$expectedPath, case$id)
    apar_control_equal(as.list(forced), case$expectedPayloadForced, case$id)
    count <- count + 1L
  }
  count
}

apar_control_csv_records <- function(root) {
  data <- apar_control_load(root, "apar-r-native-20261216/csv-record-guard-controls.json")
  count <- 0L
  for (case in data$controls) {
    path <- tempfile(fileext = ".csv")
    writeBin(charToRaw(case$csvText), path)
    read <- function() apar_control_lookup(".oba_apar_csv")(path)
    if (!is.null(case$expectedCode)) {
      apar_control_refusal(read, case$expectedCode, case$expectedPath)
    } else {
      actual <- read()
      apar_control_equal(as.double(length(actual$timestamps)), case$expectedRows, case$id)
      apar_control_equal(actual$columns$h, case$expectedH, case$id)
      if (!is.null(case$expectedClockCode)) {
        apar_control_refusal(function() apar_control_lookup(".oba_apar_clock_transport")(
          actual$timestamps), case$expectedClockCode, case$expectedClockPath)
      }
    }
    unlink(path)
    count <- count + 1L
  }
  count
}
