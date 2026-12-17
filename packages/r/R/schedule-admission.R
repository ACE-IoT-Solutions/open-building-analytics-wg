.oba_sched_policy <- function(definition) {
  entries <- jsonlite::fromJSON(file.path(definition$resources$folder, "message-policy-v2.json"),
    simplifyVector = FALSE
  )$entries
  stats::setNames(entries, vapply(entries, function(x) x$code, ""))
}

.oba_sched_keys <- function(value, allowed, prefix, path, fail, required = FALSE) {
  if (!.oba_ac_object(value, TRUE)) fail(paste0(prefix, ".object"), path)
  for (key in .oba_ac_sort_strings(.oba_ac_keys(value, TRUE))) {
    if (!any(vapply(allowed, function(name) .oba_ac_equal(key, name), FALSE))) {
      code <- if (prefix %in% c("request", "equipment")) {
        "request.unknown_member"
      } else {
        if (prefix == "columns") "column.unknown" else "parameter.unknown"
      }
      fail(code, .oba_econ_pointer(path, key))
    }
  }
  if (required) {
    for (key in allowed) {
      if (!.oba_ac_has(value, key, TRUE)) fail("request.missing_member", paste0(path, "/", key))
    }
  }
}

.oba_sched_numeric <- function(value) {
  number <- .oba_ac_number(value, TRUE)
  if (!is.finite(number)) {
    return(NULL)
  }
  token <- if (.oba_ac_owned(value, "oba_aircx_number", TRUE)) unclass(value)$token else NULL
  if (!is.null(token) && number == 0 && grepl("[1-9]", sub("[eE].*", "", token))) {
    return(NULL)
  }
  number
}

.oba_sched_admit <- function(definition, request) {
  policy <- .oba_sched_policy(definition)
  rule <- NULL
  if (.oba_ac_object(request, TRUE)) {
    value <- .oba_ac_get(request, "ruleId", TRUE)
    if (.oba_ac_text(value, TRUE)) rule <- value
  }
  fail <- function(code, path) {
    item <- policy[[code]]
    .oba_sr_error(item$kind, path, TRUE, rule, item$message)
  }
  fields <- c("profile", "ruleId", "equipment", "timestampsUtc", "columns", "params", "pollSeconds")
  .oba_sched_keys(request, fields, "request", "", fail, TRUE)
  get <- function(key) .oba_ac_get(request, key, TRUE)
  if (!.oba_ac_equal(get("profile"), .oba_sr_profile())) fail("profile.unknown", "/profile")
  source <- .oba_ac_character(get("ruleId"), TRUE, ascii = TRUE)
  sources <- .oba_sr_sources()
  if (is.null(source) || !source %in% sources) fail("rule.unknown", "/ruleId")
  slug <- sub("^openfdd[.]", "", .oba_sr_ids()[match(source, sources)])
  registry <- jsonlite::fromJSON(file.path(definition$resources$folder, paste0(slug, ".json")),
    simplifyVector = FALSE
  )
  equipment <- get("equipment")
  .oba_sched_keys(
    equipment, c("id", "kind", "siteId", "bindingWitness"),
    "equipment", "/equipment", fail
  )
  codes <- c(
    id = "equipment.id", kind = "equipment.kind", siteId = "equipment.site",
    bindingWitness = "equipment.binding"
  )
  for (key in names(codes)) {
    value <- .oba_ac_get(equipment, key, TRUE)
    if (!.oba_ac_text(value, TRUE, nonempty = TRUE)) fail(codes[[key]], paste0("/equipment/", key))
    if (key == "kind" && !any(vapply(
      registry$registryEquipmentKinds,
      function(kind) .oba_ac_equal(value, kind), FALSE
    ))) {
      fail(codes[[key]], "/equipment/kind")
    }
  }
  times <- .oba_ac_array(get("timestampsUtc"), TRUE)
  if (is.null(times)) fail("clock.array", "/timestampsUtc")
  if (!length(times)) fail("clock.empty", "/timestampsUtc")
  ticks <- vector("list", length(times))
  for (i in seq_along(times)) {
    path <- paste0("/timestampsUtc/", i - 1L)
    text <- .oba_ac_character(times[[i]], TRUE, ascii = TRUE)
    if (is.null(text) || !endsWith(text, "Z")) fail("clock.instant", path)
    ticks[[i]] <- tryCatch(.oba_source_clock_parse(text),
      oba_source_error = function(error) fail("clock.instant", path)
    )
    if (i > 1L && .oba_source_big_cmp(ticks[[i]], ticks[[i - 1L]]) <= 0) fail("clock.order", path)
  }
  roles <- unique(c(unlist(registry$declaredRoles), unlist(registry$actualSqlRoles)))
  columns <- get("columns")
  .oba_sched_keys(columns, roles, "columns", "/columns", fail)
  parsed <- stats::setNames(rep(list(rep(NA_real_, length(times))), length(roles)), roles)
  for (key in .oba_ac_sort_strings(.oba_ac_keys(columns, TRUE))) {
    name <- .oba_ac_character(key, TRUE, ascii = TRUE)
    path <- .oba_econ_pointer("/columns", key)
    values <- .oba_ac_array(.oba_ac_get(columns, key, TRUE), TRUE)
    if (is.null(values)) fail("column.array", path)
    if (length(values) != length(times)) fail("column.length", path)
    admitted <- vector("list", length(values))
    for (i in seq_along(values)) {
      value <- values[[i]]
      if (is.null(value)) next
      if (name == "occupancy_status" && .oba_ac_text(value, TRUE)) {
        admitted[i] <- list(value)
      } else {
        number <- .oba_sched_numeric(value)
        if (is.null(number)) {
          fail(
            if (name == "occupancy_status" &&
                  !.oba_ac_owned(value, "oba_aircx_number", TRUE)) {
              "cell.occupancy"
            } else {
              "cell.numeric"
            },
            .oba_ac_join(path, "/", as.character(i - 1L))
          )
        }
        admitted[i] <- list(if (name == "occupancy_status") {
          .oba_ac_string(utf8ToInt(unclass(value)$token))
        } else {
          number
        })
      }
    }
    parsed[[name]] <- if (name == "occupancy_status") {
      admitted
    } else {
      vapply(admitted, function(value) if (is.null(value)) NA_real_ else value, 0)
    }
  }
  # Absent occupancy must be a nullable text series, not numeric evidence.
  if ("occupancy_status" %in% roles && !.oba_ac_has(columns, "occupancy_status", TRUE)) {
    parsed$occupancy_status <- vector("list", length(times))
  }
  definitions <- registry$registryParameters
  params <- get("params")
  .oba_sched_keys(params, names(definitions), "params", "/params", fail)
  for (key in .oba_ac_sort_strings(.oba_ac_keys(params, TRUE))) {
    name <- .oba_ac_character(key, TRUE, ascii = TRUE)
    value <- .oba_ac_number(.oba_ac_get(params, key, TRUE), TRUE)
    item <- definitions[[name]]
    if (!is.finite(value) || value < item$min || value > item$max) {
      fail("parameter.value", .oba_econ_pointer("/params", key))
    }
  }
  chosen <- lapply(names(definitions), function(name) {
    value <- if (.oba_ac_has(params, name, TRUE)) {
      .oba_ac_number(.oba_ac_get(params, name, TRUE), TRUE)
    } else {
      definitions[[name]]$default
    }
    if (name == "confirm_seconds") value <- value / 60 * 60
    .oba_source_literal(value)$numeric
  })
  names(chosen) <- names(definitions)
  poll <- .oba_ac_number(get("pollSeconds"), TRUE)
  if (!is.finite(poll) || poll < 1) fail("poll.value", "/pollSeconds")
  list(
    source = source, equipment = .oba_ac_get(equipment, "id", TRUE), timestamps = times,
    ticks = ticks, columns = parsed, parameters = chosen
  )
}
