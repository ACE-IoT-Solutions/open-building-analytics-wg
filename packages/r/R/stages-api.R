.oba_stage_plan <- function(config) {
  if (!is.list(config)) stop("stage config must be a list")
  numeric_field <- function(value, lower, upper = Inf) {
    number <- .oba_scalar(value)
    if (is.na(number) || number < lower || number > upper) stop("invalid stage numeric setting")
    number
  }
  role <- function(value) {
    if (!is.character(value) || length(value) != 1L || is.na(value) || !nzchar(value)) {
      stop("invalid stage role or diagnostic")
    }
    value
  }
  fan <- config$fan
  if (!is.list(fan) || !fan$source %in% c("status", "command")) stop("invalid fan source")
  threshold <- numeric_field(fan$threshold, -Inf)
  if (fan$source == "command" && (threshold < 0 || threshold > 100)) stop("invalid fan threshold")
  fan_role <- role(fan$role)
  windows <- lapply(config$windows, function(window) {
    list(
      role = role(window$role), seconds = numeric_field(window$seconds, 0),
      diagnostic = role(window$diagnostic)
    )
  })
  window_roles <- vapply(windows, `[[`, "", "role")
  window_names <- vapply(windows, `[[`, "", "diagnostic")
  if (anyDuplicated(window_roles) || anyDuplicated(window_names)) {
    stop("duplicate measurement binding")
  }
  if (any(window_names %in% c("modeSuppressed", "testModeActive"))) stop("reserved diagnostic")
  required <- if (is.null(config$current_required)) character() else config$current_required
  if (!is.character(required) || anyNA(required) || any(!nzchar(required))) {
    stop("invalid required roles")
  }
  required <- unique(c(required, window_roles))
  gate <- config$gate
  if (!is.null(gate)) {
    allowed <- unlist(gate$allowed)
    invalid <- !length(allowed) || anyDuplicated(allowed) || !is.numeric(allowed)
    if (invalid || anyNA(allowed) || any(!allowed %in% 1:5)) {
      stop("invalid state gate")
    }
    gate <- list(role = role(gate$role), allowed = allowed)
  }
  gap <- numeric_field(config$max_gap_seconds, 0)
  if (gap == 0) stop("max gap must be positive")
  p <- list(
    maxGapSeconds = gap, holdoffSeconds = 0,
    confirmationSeconds = numeric_field(config$confirmation_seconds, 0),
    coverageFloor = numeric_field(config$coverage_floor, 0, 1)
  )
  list(
    card = list(pipeline = list()), p = p, windows = windows, gate = gate,
    required = required, computed = character(), fan = fan_role,
    fan_source = fan$source, threshold = threshold
  )
}

.oba_stage_frame <- function(inputs, roles) {
  valid <- is.list(inputs) && is.list(inputs$columns) && !is.null(names(inputs$columns))
  malformed <- anyNA(names(inputs$columns)) || anyDuplicated(names(inputs$columns))
  if (!valid || malformed || !.oba_vector(inputs$timestamps)) {
    stop("stage inputs need timestamps and named numerical columns")
  }
  times <- vapply(inputs$timestamps, .oba_scalar, 0.0)
  if (anyNA(times) || any(diff(times) <= 0)) stop("stage timestamps must strictly increase")
  columns <- inputs$columns
  if (length(setdiff(roles, names(columns)))) stop("missing stage columns")
  valid <- vapply(columns, function(x) .oba_vector(x) && length(x) == length(times), FALSE)
  if (!all(valid)) stop("invalid stage column lengths")
  dates <- as.POSIXct(times, origin = "1970-01-01", tz = "UTC")
  frame <- data.table::data.table(timestamp_utc = dates)
  keys <- stats::setNames(paste0(".oba_input_", seq_along(roles)), roles)
  for (name in roles) {
    values <- vapply(columns[[name]], .oba_scalar, 0.0)
    data.table::set(frame, j = keys[[name]], value = values)
  }
  list(frame = frame, keys = keys)
}

#' Evaluate independent held measurement windows around a native predicate
#' @param inputs Numeric timestamps/columns input, as for the classifier.
#' @param config Typed plan list: fan(role,source,threshold), windows of
#'   (role,seconds,diagnostic), optional gate(role,allowed), current_required,
#'   max_gap_seconds, confirmation_seconds and coverage_floor.
#' @param predicate A handwritten function(current, processed) returning one
#'   logical scalar (NA is unknown). Both operands are named numeric vectors.
#' @return A data frame with raw/confirmed, summary, diagnostics and timeline
#'   attributes. This primitive API has no startup/mode/test controls; rule APIs
#'   bind those stages from the canonical card separately.
#' @export
oba_evaluate_stages <- function(inputs, config, predicate) {
  plan <- .oba_stage_plan(config)
  roles <- unique(c(plan$fan, plan$required, plan$gate$role))
  transport <- .oba_stage_frame(inputs, roles)
  remap <- function(role) unname(transport$keys[role])
  plan$fan <- remap(plan$fan)
  plan$required <- remap(plan$required)
  plan$windows <- lapply(plan$windows, function(window) {
    window$role <- remap(window$role)
    window
  })
  if (!is.null(plan$gate)) plan$gate$role <- remap(plan$gate$role)
  if (!is.function(predicate)) stop("predicate must be a native function")
  kernel <- function(current, processed) {
    names(current) <- roles
    names(processed) <- roles
    value <- predicate(current, processed)
    if (!is.logical(value) || length(value) != 1L) stop("predicate must return logical scalar")
    list(raw = value, diagnostics = list())
  }
  .oba_stage_fold(transport$frame, plan, kernel)
}
