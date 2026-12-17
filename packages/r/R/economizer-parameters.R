.oba_econ_parameters <- function(definition, supplied, lexical = FALSE) {
  if (is.null(supplied)) supplied <- .oba_ac_empty_object()
  if (!.oba_econ_object(supplied, lexical)) {
    .oba_econ_error("invalid_parameter", "Expected parameter mapping", "/params")
  }
  definitions <- definition$metadata$parameters
  declared <- vapply(definitions, function(entry) entry$name, "")
  for (key in .oba_ac_keys(supplied, lexical)) {
    allowed <- any(vapply(c(declared, "require_operational_gate"), function(name) {
      .oba_ac_equal(key, name)
    }, FALSE))
    if (!allowed) {
      .oba_econ_error(
        "invalid_parameter", "Unknown canonical parameter",
        .oba_econ_pointer("/params", key)
      )
    }
  }
  chosen <- list()
  for (entry in definitions) {
    name <- entry$name
    value <- if (.oba_ac_has(supplied, name, lexical)) {
      .oba_ac_get(supplied, name, lexical)
    } else if (name == "require_run_proof" &&
                 .oba_ac_has(supplied, "require_operational_gate", lexical)) {
      .oba_ac_get(supplied, "require_operational_gate", lexical)
    } else {
      entry$default
    }
    number <- .oba_ac_number(value, lexical)
    if (!is.finite(number) || number < entry$min || number > entry$max) {
      .oba_econ_error(
        "invalid_parameter", "Expected finite parameter within bounds",
        paste0("/params/", name)
      )
    }
    chosen[[name]] <- number
  }
  minutes <- chosen$confirmationSeconds / 60
  effective <- minutes * 60
  if (!is.finite(minutes) || !is.finite(effective) ||
        (chosen$confirmationSeconds != 0 && minutes == 0)) {
    .oba_econ_error(
      "invalid_parameter", "Confirmation wire conversion refusal",
      "/params/confirmationSeconds"
    )
  }
  list(
    values = chosen, confirmation = .oba_source_literal(effective)$numeric,
    startup_rows = max(1, ceiling(600 / chosen$pollSeconds))
  )
}
