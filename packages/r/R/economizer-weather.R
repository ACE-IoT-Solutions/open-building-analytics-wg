# Exact calendar microticks are ordered as nonnegative padded integers, never binary64.
.oba_econ_tick_key <- function(tick) {
  shifted <- .oba_source_big_add(tick, .oba_source_big("62135596800000000"))
  text <- .oba_source_big_text(shifted)
  paste0(strrep("0", 18L - nchar(text)), text)
}

.oba_econ_weather <- function(frame) {
  roles <- c("weather_service_air_temperature", "weather_service_air_dew_point_temperature")
  result <- stats::setNames(vector("list", 2L), roles)
  for (role in roles) {
    points <- new.env(hash = TRUE, parent = emptyenv())
    if (!is.null(frame)) {
      for (i in seq_along(frame$ticks)) {
        value <- frame$columns[[role]][i]
        if (is.na(value)) next
        key <- .oba_econ_tick_key(frame$ticks[[i]])
        if (exists(key, points, inherits = FALSE)) {
          old <- get(key, points, inherits = FALSE)
          value <- max(value, old$value)
        }
        assign(key, list(tick = frame$ticks[[i]], value = value), points)
      }
    }
    keys <- sort(ls(points, all.names = TRUE), method = "radix")
    result[[role]] <- list(
      keys = keys, points = lapply(keys, get, envir = points, inherits = FALSE)
    )
  }
  result
}

.oba_econ_fill_weather <- function(history, weather) {
  for (role in names(weather)) {
    if (!role %in% names(history$columns)) next
    series <- weather[[role]]
    for (i in seq_along(history$ticks)) {
      if (!is.na(history$columns[[role]][i])) next
      key <- .oba_econ_tick_key(history$ticks[[i]])
      low <- 1L
      high <- length(series$keys)
      prior <- 0L
      while (low <= high) {
        middle <- low + (high - low) %/% 2L
        if (.oba_ac_string_compare(series$keys[middle], key) <= 0L) {
          prior <- middle
          low <- middle + 1L
        } else {
          high <- middle - 1L
        }
      }
      if (prior == 0L) next
      point <- series$points[[prior]]
      age <- .oba_source_big_sub(history$ticks[[i]], point$tick)
      if (.oba_source_big_cmp(age, .oba_source_big("1500000000")) <= 0L) {
        history$columns[[role]][i] <- point$value
      }
    }
  }
  history
}
