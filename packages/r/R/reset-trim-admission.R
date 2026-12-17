.oba_rt_numeric <- function(value, code, path, fail) {
  number <- .oba_ac_number(value, TRUE)
  if (!is.finite(number)) fail(code, path)
  if (.oba_ac_owned(value, "oba_aircx_number", TRUE) && number == 0 &&
        grepl("\\A-?[0-9]+\\z", unclass(value)$token, perl = TRUE)) {
    number <- 0
  }
  number
}

.oba_rt_shape <- function(value, fields) {
  .oba_ac_object(value, TRUE) && length(.oba_ac_keys(value, TRUE)) == length(fields) &&
    all(vapply(fields, function(key) .oba_ac_has(value, key, TRUE), FALSE))
}

.oba_rt_admit <- function(definition, request) {
  fail <- function(code, path) .oba_sr_error(code, path, FALSE)
  fields <- c("profile_id", "rule_id", "poll_seconds", "parameters", "history")
  if (!.oba_rt_shape(request, fields)) fail("shape", "")
  get <- function(key) .oba_ac_get(request, key, TRUE)
  if (!.oba_ac_equal(get("profile_id"), .oba_sr_profile(FALSE))) fail("profile", "/profile_id")
  source <- .oba_ac_character(get("rule_id"), TRUE, ascii = TRUE)
  if (is.null(source) || !source %in% c("RESET-1", "TRIM-1")) fail("rule", "/rule_id")
  if (source != definition$source) fail("invalid_configuration", "/rule_id")
  poll <- .oba_rt_numeric(get("poll_seconds"), "poll", "/poll_seconds", fail)
  if (poll < 1) fail("poll", "/poll_seconds")
  params <- get("parameters")
  if (!.oba_ac_object(params, TRUE)) fail("shape", "/parameters")
  has <- function(key) .oba_ac_has(params, key, TRUE)
  for (key in c("minimum_active_coverage_pct", "startup_delay_min")) {
    if (has(key)) fail("retired_parameter", paste0("/parameters/", key))
  }
  definitions <- definition$resources$catalog[[definition$id]]$parameters
  names(definitions) <- vapply(definitions, function(value) value$name, "")
  chosen <- lapply(definitions, function(value) value$default)
  keys <- .oba_ac_keys(params, TRUE)
  keys <- Filter(function(key) !.oba_ac_equal(key, "require_operational_gate"), keys)
  if (has("require_operational_gate") && !has("require_run_proof")) {
    keys[[length(keys) + 1L]] <- .oba_ac_string(utf8ToInt("require_run_proof"))
  }
  for (key in keys) {
    name <- .oba_ac_character(key, TRUE, ascii = TRUE)
    path <- .oba_econ_pointer("/parameters", key)
    if (is.null(name) || !name %in% names(definitions)) fail("unknown_parameter", path)
    value <- if (name == "require_run_proof" && !has(name)) {
      .oba_ac_get(params, "require_operational_gate", TRUE)
    } else {
      .oba_ac_get(params, key, TRUE)
    }
    number <- .oba_rt_numeric(value, "parameter_number", path, fail)
    bound <- definitions[[name]]
    if (number < bound$min || number > bound$max) fail("parameter_range", path)
    chosen[[name]] <- number
  }
  history <- .oba_ac_array(get("history"), TRUE)
  if (is.null(history)) fail("shape", "/history")
  roles <- c(
    "operating_status", "supply_fan_operating_status", "supply_fan_command",
    "discharge_air_temperature_setpoint", "outdoor_air_intake_temperature",
    "discharge_air_static_pressure", "discharge_air_static_pressure_reset_request_count",
    "discharge_air_temperature", "weather_service_air_temperature",
    "discharge_air_static_pressure_setpoint"
  )
  rows <- vector("list", length(history))
  identities <- character(length(history))
  for (i in seq_along(history)) {
    path <- paste0("/history/", i - 1L)
    row <- history[[i]]
    if (!.oba_rt_shape(row, c("equipment_id", "timestamp_utc", "values"))) fail("shape", path)
    equipment <- .oba_ac_get(row, "equipment_id", TRUE)
    if (!.oba_ac_text(equipment, TRUE, nonempty = TRUE)) {
      fail("equipment", paste0(path, "/equipment_id"))
    }
    timestamp <- .oba_ac_get(row, "timestamp_utc", TRUE)
    text <- .oba_ac_character(timestamp, TRUE, ascii = TRUE)
    pattern <- "\\A[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\\.[0-9]{1,6})?Z\\z"
    if (is.null(text) || !grepl(pattern, text, perl = TRUE)) {
      fail("timestamp", paste0(path, "/timestamp_utc"))
    }
    tick <- tryCatch(.oba_source_clock_parse(text),
      oba_source_error = function(error) fail("timestamp", paste0(path, "/timestamp_utc"))
    )
    values <- .oba_ac_get(row, "values", TRUE)
    if (!.oba_ac_object(values, TRUE)) fail("shape", paste0(path, "/values"))
    admitted <- stats::setNames(as.list(rep(NA_real_, length(roles))), roles)
    for (key in .oba_ac_keys(values, TRUE)) {
      name <- .oba_ac_character(key, TRUE, ascii = TRUE)
      role_path <- .oba_econ_pointer(paste0(path, "/values"), key)
      if (is.null(name) || !name %in% roles) fail("unknown_role", role_path)
      value <- .oba_ac_get(values, key, TRUE)
      if (!is.null(value)) {
        number <- .oba_rt_numeric(value, "role_number", role_path, fail)
        if (name == "discharge_air_static_pressure_reset_request_count" && number < 0) {
          fail("request_count", role_path)
        }
        admitted[[name]] <- number
      }
    }
    identity <- paste0("e", paste(as.integer(.oba_ac_points(equipment, TRUE)), collapse = "."))
    identities[i] <- paste(identity, .oba_source_big_text(tick), sep = "/")
    rows[[i]] <- list(
      equipment = equipment, identity = identity, timestamp = timestamp,
      tick = tick, values = admitted, index = i
    )
  }
  # Preserve whole-history validation priority before duplicate-pair refusal.
  seen <- new.env(hash = TRUE, parent = emptyenv())
  for (i in seq_along(identities)) {
    key <- identities[i]
    if (exists(key, seen, inherits = FALSE)) {
      fail("duplicate_timestamp", paste0("/history/", i - 1L, "/timestamp_utc"))
    }
    assign(key, TRUE, seen)
  }
  list(source = source, controls = chosen, rows = rows)
}
