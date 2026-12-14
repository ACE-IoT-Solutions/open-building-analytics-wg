.oba_predicate <- function(id, v, times, history, now, p) {
  if (id == "g36.mzvav.fc01") {
    instant <- as.double(.oba_fc01(v, p))
    pressure <- .oba_mean(
      times, history[["discharge_air_static_pressure"]], now, p$smoothingSeconds
    )
    v[["discharge_air_static_pressure"]] <- pressure
    raw <- if (is.na(pressure)) NA else .oba_fc01(v, p)
    return(list(raw = raw, diagnostics = c(averagedPressure = pressure, rawInstant = instant)))
  }
  role <- if (id == "g36.mzvav.fc04") "operating_state" else "sensor_value"
  values <- .oba_values(times, history[[role]], now, p$windowSeconds)
  if (id == "g36.mzvav.fc04") {
    count <- if (is.null(values)) NA_real_ else sum(diff(values) != 0)
    return(list(
      raw = if (is.na(count)) NA else .oba_fc04(count, p),
      diagnostics = c(transitionCount = count)
    ))
  }
  range <- if (is.null(values)) NA_real_ else diff(range(utils::head(values, -1)))
  list(
    raw = if (is.na(range)) NA else .oba_flatline(range, p),
    diagnostics = c(rollingRange = range)
  )
}
