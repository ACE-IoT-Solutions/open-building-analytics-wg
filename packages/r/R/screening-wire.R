# Internal adapters; public wrappers own selector/card/streaming preaccess gates.
# No file entry point: a caller's readBin promise is forced only after configuration.
.oba_s6_wire_json <- function(rule_id, request) {
  value <- .oba_s6_wire_parse(request, "/request")
  definition <- .oba_s6_definition(rule_id)
  config <- .oba_s6_wire_configuration(definition, value, "/request")
  if (!.oba_s6_wire_shape(value, c("input", "screeningBinding"), "params")) {
    .oba_s6_wire_error(
      "invalid_input", "Expected input, screeningBinding and optional params", "/request"
    )
  }
  history <- .oba_s6_wire_frame(definition, .oba_s6_wire_get(value, "input"), config$binding)
  .oba_s6_fold_history(rule_id, history, config$parameters)
}

.oba_s6_wire_csv <- function(rule_id, csv_bytes, configuration) {
  value <- .oba_s6_wire_parse(configuration, "/configuration")
  definition <- .oba_s6_definition(rule_id)
  config <- .oba_s6_wire_configuration(definition, value, "/configuration")
  if (!.oba_s6_wire_shape(value, "screeningBinding", "params")) {
    .oba_s6_wire_error(
      "invalid_input", "Expected screeningBinding and optional params", "/configuration"
    )
  }
  input <- .oba_s6_wire_csv_input(csv_bytes)
  history <- .oba_s6_wire_frame(definition, input, config$binding)
  .oba_s6_fold_history(rule_id, history, config$parameters)
}
