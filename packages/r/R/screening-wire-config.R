.oba_s6_wire_parameters <- function(definition, value) {
  if (is.null(value)) {
    return(.oba_s6_parameters(definition, list()))
  }
  if (!.oba_ac_object(value, TRUE)) {
    .oba_s6_wire_error("invalid_parameter", "Expected a parameter mapping", "/params")
  }
  declared <- vapply(definition$parameters, function(x) x$name, "")
  keys <- .oba_s6_wire_keys(value)
  # Unknown keys precede value checks, as in the typed Source adapter.
  for (key in keys) {
    if (!any(vapply(declared, function(name) .oba_ac_equal(key, name), FALSE))) {
      .oba_s6_wire_error(
        "invalid_parameter", "Unknown canonical parameter", .oba_s6_wire_pointer("/params", key)
      )
    }
  }
  overrides <- list()
  for (key in keys) {
    name <- .oba_ac_character(key, TRUE, ascii = TRUE)
    overrides[name] <- list(.oba_s6_wire_cell(.oba_s6_wire_get(value, key)))
  }
  .oba_s6_parameters(definition, overrides)
}

.oba_s6_wire_binding <- function(definition, value) {
  if (!.oba_s6_wire_shape(value, c(
    "equipmentId", "sourceRoleColumns", "resolvedProofProvenance"
  ))) {
    .oba_s6_wire_error(
      "invalid_binding", "Expected the exact explicit screening binding", "/screeningBinding"
    )
  }
  for (key in c("equipmentId", "resolvedProofProvenance")) {
    if (!.oba_s6_wire_nonblank(.oba_s6_wire_get(value, key))) {
      .oba_s6_wire_error(
        "invalid_binding", "Expected a nonempty explicit binding", paste0("/screeningBinding/", key)
      )
    }
  }
  required <- vapply(definition$roles$required, function(x) x$name, "")
  optional <- vapply(definition$roles$optional, function(x) x$name, "")
  mapping <- .oba_s6_wire_get(value, "sourceRoleColumns")
  valid <- .oba_s6_wire_shape(mapping, required, optional)
  if (valid) {
    valid <- all(vapply(.oba_s6_wire_keys(mapping), function(key) {
      .oba_ac_equal(key, .oba_s6_wire_get(mapping, key))
    }, FALSE))
  }
  if (!valid) {
    .oba_s6_wire_error(
      "invalid_binding", "Required roles need distinct declared identity bindings",
      "/screeningBinding/sourceRoleColumns"
    )
  }
  value
}

.oba_s6_wire_configuration <- function(definition, value, path) {
  if (!.oba_ac_object(value, TRUE)) {
    .oba_s6_wire_error("invalid_input", "Expected a request object", path)
  }
  # Do not inspect binding/input before all parameter checks finish.
  p <- .oba_s6_wire_parameters(definition, .oba_s6_wire_get(value, "params"))
  binding <- .oba_s6_wire_binding(definition, .oba_s6_wire_get(value, "screeningBinding"))
  list(parameters = p, binding = binding)
}
