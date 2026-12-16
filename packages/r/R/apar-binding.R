.oba_apar_binding <- function(binding, contract) {
  required <- c(
    "classifierId", "equipmentId", "topology", "occupancyColumn", "tolerances",
    "commands", "mode"
  )
  .oba_apar_object(binding, required, required, "")
  if (!identical(binding$classifierId, "oba-apar-context-v1")) {
    .oba_apar_config_error("/classifierId")
  }
  if (!identical(binding$topology, "single-duct-hydronic-ahu")) {
    .oba_apar_error("unsupported_topology", "/topology", "requires a hydronic single-duct AHU")
  }
  binding$equipmentId <- .oba_apar_text(binding$equipmentId, "/equipmentId")
  binding$occupancyColumn <- .oba_apar_text(binding$occupancyColumn, "/occupancyColumn")
  binding$tolerances <- .oba_apar_tolerances(binding$tolerances, contract$parameters, "/tolerances")
  needed <- c(h = "heatingColumn", c = "coolingColumn", d = "mixingColumn")
  command_keys <- unname(needed[intersect(names(needed), contract$description$symbols)])
  if ("d" %in% contract$description$symbols) command_keys <- c(command_keys, "minimumMixingCommand")
  binding$commands <- .oba_apar_command_binding(binding$commands, "/commands", command_keys)
  mode <- binding$mode
  if (!is.list(mode) || is.object(mode) || identical(attr(mode, "oba_json_kind"), "array") ||
        (length(mode) && is.null(names(mode)))) {
    .oba_apar_config_error("/mode", "expected an object")
  }
  if (!identical(mode$kind, "supplied") && !identical(mode$kind, "derived")) {
    .oba_apar_config_error("/mode/kind")
  }
  if (identical(mode$kind, "supplied")) {
    .oba_apar_object(
      mode, c("kind", "column", "provenance"),
      c("kind", "column", "provenance"), "/mode"
    )
    mode$column <- .oba_apar_text(mode$column, "/mode/column")
    provenance <- mode$provenance
    .oba_apar_object(
      provenance, c("classifierId", "policyId", "tolerances"),
      c("classifierId", "policyId", "tolerances"), "/mode/provenance"
    )
    if (!identical(provenance$classifierId, "oba-apar-context-v1")) {
      .oba_apar_config_error("/mode/provenance/classifierId")
    }
    if (!identical(provenance$policyId, "oba-apar-table-v1")) {
      .oba_apar_config_error("/mode/provenance/policyId")
    }
    mode$provenance$tolerances <- .oba_apar_tolerances(
      provenance$tolerances,
      contract$parameters, "/mode/provenance/tolerances"
    )
  } else {
    keys <- c("heatingColumn", "coolingColumn", "mixingColumn", "minimumMixingCommand")
    .oba_apar_object(mode, c("kind", keys), c("kind", keys), "/mode")
    commands <- .oba_apar_command_binding(mode[keys], "/mode", keys)
    mode <- c(list(kind = "derived"), commands)
    for (key in command_keys) {
      if (!identical(binding$commands[[key]], mode[[key]])) {
        .oba_apar_config_error(paste0("/commands/", key), "context and predicate sources differ")
      }
    }
  }
  binding$mode <- mode
  binding
}

.oba_apar_required_columns <- function(binding, description) {
  result <- c(binding$occupancyColumn, unname(description$roles[
    !description$symbols %in% c("h", "c", "d")
  ]))
  if (description$changeover) result <- c(result, "apar_economizer_changeover_temperature")
  if (identical(binding$mode$kind, "supplied")) result <- c(result, binding$mode$column)
  for (source in list(
    binding$commands, if (identical(binding$mode$kind, "derived")) binding$mode
  )) {
    if (is.null(source)) next
    for (key in c("heatingColumn", "coolingColumn", "mixingColumn")) {
      if (!is.null(source[[key]])) result <- c(result, source[[key]])
    }
    if (!is.null(source$minimumMixingCommand$column)) {
      result <- c(result, source$minimumMixingCommand$column)
    }
  }
  unique(result)
}
