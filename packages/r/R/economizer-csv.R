# Only the codepoint CSV scanner and scalar-number conversion are reused from S6.
# ECON framing follows its own pinned DictReader adapter (unmapped empty headers allowed).
.oba_econ_csv_frame <- function(bytes, identities = TRUE, path = "/csv") {
  tryCatch(
    {
      reader <- .oba_s6_wire_csv_reader(bytes)
      header <- reader$read_record()
      stamp <- which(vapply(header, function(key) .oba_ac_equal(key, "timestamp_utc"), FALSE))
      valid <- length(header) > 0L && length(stamp) == 1L
      if (valid) {
        for (i in seq_along(header)) {
          if (i > 1L && any(vapply(header[seq_len(i - 1L)], function(key) {
            .oba_ac_equal(header[[i]], key)
          }, FALSE))) {
            valid <- FALSE
          }
        }
      }
      if (!valid) {
        .oba_econ_error("invalid_input", "Expected unique headers and timestamp_utc", path)
      }
      identity <- which(vapply(header, function(key) .oba_ac_equal(key, "equipment_id"), FALSE))
      selected <- setdiff(seq_along(header), c(stamp, identity))
      columns <- lapply(selected, function(i) list())
      times <- ids <- list()
      at <- 0L
      repeat {
        row <- reader$read_record()
        if (is.null(row)) break
        if (!length(row)) next
        if (length(row) != length(header)) {
          .oba_econ_error("invalid_input", "CSV row width differs from header", path)
        }
        at <- at + 1L
        times[[at]] <- row[[stamp]]
        if (identities && length(identity)) ids[[at]] <- row[[identity]]
        for (i in seq_along(selected)) {
          columns[[i]][at] <- list(.oba_s6_wire_csv_number(row[[selected[i]]]))
        }
      }
      array <- function(values) structure(values, class = "oba_aircx_array")
      keys <- lapply(c("timestamps", "columns"), function(key) .oba_ac_string(utf8ToInt(key)))
      values <- list(array(times), .oba_ac_map(header[selected], lapply(columns, array)))
      if (identities && length(identity)) {
        keys[[3L]] <- .oba_ac_string(utf8ToInt("equipment_ids"))
        values[[3L]] <- array(ids)
      }
      .oba_ac_map(keys, values)
    },
    oba_screening_error = function(error) {
      .oba_econ_error("invalid_input", unclass(error)$message, path)
    }
  )
}

.oba_econ_csv_candidate <- function(definition, csv, configuration, weather_csv = NULL) {
  value <- .oba_econ_parse(configuration)
  if (!.oba_econ_object(value, TRUE)) {
    .oba_econ_error("invalid_input", "Expected configuration object", "/input")
  }
  p <- .oba_econ_parameters(definition, .oba_ac_get(value, "params", TRUE), TRUE)
  # Configuration presence is checked before either caller CSV promise is opened.
  weather <- .oba_ac_get(value, "weather", TRUE)
  bound <- .oba_econ_binding(
    definition, .oba_ac_get(value, "economizerBinding", TRUE),
    if (definition$number %in% c(3L, 6L)) {
      NULL
    } else {
      if (is.null(weather)) weather_csv else weather
    }, TRUE
  )
  history <- .oba_econ_frame(.oba_econ_csv_frame(csv), definition, bound, TRUE)
  if (definition$number %in% c(3L, 6L)) {
    points <- if (is.null(weather_csv)) {
      NULL
    } else {
      .oba_econ_frame(
        .oba_econ_csv_frame(weather_csv, FALSE, "/weather"), definition,
        lexical = TRUE
      )
    }
    history <- .oba_econ_fill_weather(history, .oba_econ_weather(points))
  }
  .oba_econ_fold(definition, history, p)
}

#' Evaluate economizer CSV bytes after exact configuration preflight
#' @inheritParams oba_run_economizer
#' @param csv Scalar CSV text or unclassed raw UTF8; never a guessed file path.
#' @param configuration Raw UTF8 or JSON text containing params and economizerBinding.
#' @param weather_csv Optional passive weather CSV, only for ECON-3 and ECON-6.
#'   Both CSV streams retain the original permissive quote dialect and 131072
#'   character field limit; equipment strings and headers retain Unicode/NUL.
#' @return Exact result or typed error as JSON text. Parameter and binding checks
#'   precede forcing csv. History validation precedes forcing weather_csv.
#' @export
oba_run_economizer_csv_json <- function(
  rule_id, csv, configuration, weather_csv = NULL,
  streaming = FALSE
) {
  .oba_econ_json_result({
    definition <- .oba_econ_admission(rule_id)
    .oba_econ_batch_only(streaming)
    .oba_econ_csv_candidate(definition, csv, configuration, weather_csv)
  })
}
