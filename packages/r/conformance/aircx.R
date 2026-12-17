# Full public completed records against pinned original hand bodies; no detector math.
aircx_context <- function(namespace) {
  lookup <- function(name) base::get(name, envir = namespace, inherits = FALSE)
  list(
    parse = lookup(".oba_ac_json_parse"), write = lookup(".oba_ac_json_write"),
    object = lookup(".oba_ac_object"), keys = lookup(".oba_ac_keys"), values =
      lookup(".oba_ac_values"),
    get = lookup(".oba_ac_get"), has = lookup(".oba_ac_has"), array = lookup(".oba_ac_array"),
    text = lookup(".oba_ac_character"), equal = lookup(".oba_ac_equal"), number =
      lookup(".oba_ac_number"),
    owned = lookup(".oba_ac_owned"), map = lookup(".oba_ac_map"), string =
      lookup(".oba_ac_string")
  )
}

aircx_read <- function(path, context) context$parse(readBin(path, "raw", n = file.info(path)$size))

aircx_replace <- function(object, key, value, context) {
  keys <- context$keys(object, TRUE)
  values <- context$values(object, TRUE)
  index <- which(vapply(keys, context$equal, FALSE, right = key))
  if (!length(index)) {
    index <- length(keys) + 1L
    keys[index] <- list(key)
  }
  values[index] <- list(value)
  context$map(keys, values)
}

aircx_frame <- function(case, context) {
  input <- context$get(case, "input", TRUE)
  if (context$has(input, "rows", TRUE)) {
    return(input)
  }
  blocks <- context$array(context$get(input, "blocks", TRUE), TRUE)
  rows <- list()
  for (block in blocks) {
    tick <- context$text(context$get(block, "startMicroseconds", TRUE))
    step <- context$text(context$get(block, "stepMicroseconds", TRUE))
    repeat_count <- context$number(context$get(block, "repeat", TRUE), TRUE)
    if (!is.finite(repeat_count) || repeat_count < 1 || repeat_count !=
          floor(repeat_count)) {
      stop("invalid fixture run length")
    }
    for (i in seq_len(repeat_count)) {
      rows[length(rows) + 1L] <- list(list(
        epochMicroseconds = tick, values =
          context$get(block, "values", TRUE)
      ))
      tick <- aircx_fixture_add(tick, step)
    }
  }
  list(columns = context$get(input, "columns", TRUE), rows = rows)
}

aircx_expected <- function(expected, frame, context) {
  if (!context$has(expected, "encoding", TRUE)) {
    return(expected)
  }
  if (!context$equal(
    context$get(expected, "encoding", TRUE),
    "rle-observations"
  )) {
    stop("unknown AIRCx encoding")
  }
  envelope <- context$get(expected, "envelope", TRUE)
  if (context$has(envelope, "error", TRUE)) {
    return(envelope)
  }
  rows <- context$array(context$get(frame, "rows", TRUE), TRUE)
  observations <- list()
  get <- function(value, key = NULL) {
    if (is.null(key)) context$text(value) else context$get(value, key, TRUE)
  }
  for (block in context$array(context$get(expected, "observationBlocks", TRUE), TRUE)) {
    repeat_count <- context$number(context$get(block, "repeat", TRUE), TRUE)
    for (i in seq_len(repeat_count)) {
      index <- length(observations) + 1L
      if (index > length(rows)) stop("hand observation exceeds original input")
      observation <- aircx_replace(
        context$get(block, "value", TRUE), "timestampMicros",
        aircx_fixture_tick(rows[[index]], get), context
      )
      observations[index] <- list(observation)
    }
  }
  if (length(observations) != length(rows)) stop("hand observations do not cover original input")
  aircx_replace(envelope, "observationEligibility", observations, context)
}

aircx_same <- function(actual, expected, context, path = "") {
  a_object <- context$object(actual, TRUE)
  e_object <- context$object(expected, TRUE)
  if (a_object || e_object) {
    if (!(a_object && e_object)) {
      return(FALSE)
    }
    keys <- context$keys(expected, TRUE)
    if (length(keys) != length(context$keys(actual, TRUE))) {
      return(FALSE)
    }
    return(all(vapply(keys, function(key) {
      context$has(actual, key, TRUE) &&
        aircx_same(
          context$get(actual, key, TRUE), context$get(expected, key, TRUE), context,
          paste0(path, "/", context$text(key))
        )
    }, FALSE)))
  }
  a_array <- context$array(actual, TRUE)
  e_array <- context$array(expected, TRUE)
  if (!is.null(a_array) || !is.null(e_array)) {
    if (is.null(a_array) || is.null(e_array) || length(a_array) != length(e_array)) {
      return(FALSE)
    }
    return(all(vapply(seq_along(e_array), function(i) {
      aircx_same(
        a_array[[i]], e_array[[i]],
        context,
        paste0(path, "/", aircx_fixture_digits(i - 1L))
      )
    }, FALSE)))
  }
  if (is.null(actual) || is.null(expected)) {
    return(is.null(actual) && is.null(expected))
  }
  a_number <- context$owned(actual, "oba_aircx_number", TRUE)
  e_number <- context$owned(expected, "oba_aircx_number", TRUE)
  if (a_number || e_number) {
    if (!(a_number && e_number)) {
      return(FALSE)
    }
    a <- context$number(actual, TRUE)
    b <- context$number(expected, TRUE)
    if (!is.finite(a) || !is.finite(b) || !identical(
      writeBin(a, raw(), size = 8L, endian = "big"),
      writeBin(b, raw(),
        size = 8L, endian =
          "big"
      )
    )) {
      return(FALSE)
    }
    numeric_fields <- c("value", "canonicalValue", "nominalSourceValue", "effectiveWireValue")
    if (tail(strsplit(path, "/", fixed = TRUE)[[1L]], 1L) %in% numeric_fields) {
      return(TRUE)
    }
    token_a <- unclass(actual)[["token", exact = TRUE]]
    token_b <- unclass(expected)[["token", exact = TRUE]]
    integer_a <- grepl("^-?(0|[1-9][0-9]*)$", token_a)
    integer_b <- grepl("^-?(0|[1-9][0-9]*)$", token_b)
    return(integer_a && integer_b)
  }
  if (context$owned(actual, "oba_aircx_string", TRUE) || context$owned(
    expected,
    "oba_aircx_string", TRUE
  )) {
    return(context$equal(actual, expected))
  }
  identical(actual, expected)
}

aircx_conformance <- function(root, id, namespace) {
  context <- aircx_context(namespace)
  base::get(".oba_ac_admission", envir = namespace, inherits = FALSE)(id)
  custody_path <- file.path(root, "spec/aircx/vector-custody", paste0(id, ".json"))
  if (digest::digest(file = custody_path, algo = "sha256") !=
        aircx_authority()[[id]]) {
    stop("AIRCx authority checksum mismatch")
  }
  custody <- jsonlite::fromJSON(custody_path, simplifyVector = FALSE)
  if (!identical(custody$conditionId, id)) stop("AIRCx authority condition mismatch")
  folder <- sub("^aircx[.]", "", id)
  vector_root <- file.path(root, "rules/aircx", folder, "vectors")
  actual_cases <- sort(list.files(vector_root,
    pattern = "^case[.]json$", recursive = TRUE,
    full.names = TRUE
  ))
  records <- custody$vectors
  paths <- vapply(records, function(record) file.path(vector_root, record$id, "case.json"), "")
  if (anyDuplicated(paths) || !setequal(
    paths,
    actual_cases
  )) {
    stop("AIRCx case membership differs from original authority")
  }
  results <- list()
  for (record in records) {
    directory <- file.path(vector_root, record$id)
    for (name in c("case.json", "expected.json")) {
      if (digest::digest(file = file.path(directory, name), algo = "sha256") !=
            record[[name]]) {
        stop("AIRCx hand checksum mismatch")
      }
    }
    case <- aircx_read(file.path(directory, "case.json"), context)
    if (!context$equal(context$get(case, "id", TRUE), record$id) ||
      !context$equal(
        context$get(case, "conditionId", TRUE),
        id
      )) {
      stop("AIRCx case identity mismatch")
    }
    frame <- aircx_frame(case, context)
    expected <- aircx_expected(
      aircx_read(file.path(directory, "expected.json"), context),
      frame, context
    )
    request <- list(
      frame = frame, aircx_binding = context$get(case, "binding", TRUE),
      parameters = context$get(case, "parameters", TRUE)
    )
    actual_text <- base::get(
      "oba_run_aircx_json", envir = namespace, inherits = FALSE
    )(
      id, context$write(request)
    )
    actual <- context$parse(actual_text)
    passed <- aircx_same(actual, expected, context)
    results[length(results) + 1L] <- list(list(
      ruleId = id, caseId = record$id, level = 2L,
      pass = passed, differences = I(if (passed) character() else "completed-window body differs"),
      implementationVersion = as.character(packageVersion("openbuildinganalytics")),
      runtimeVersion = R.version.string
    ))
    if (!passed) message(id, "/", record$id, ": completed-window body differs")
  }
  results
}
