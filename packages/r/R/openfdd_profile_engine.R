.oba_source_fold <- function(
  rule_id,
  input,
  params = list(),
  root = NULL,
  diagnostics = FALSE
) {
  registry <- .oba_source_registry(root)
  profile <- .oba_source_profile(rule_id, registry)
  parameters <- .oba_source_parameters(profile, params, registry)
  history <- .oba_source_frame(profile, input)
  rows <- lapply(
    seq_len(nrow(input)),
    function(i) {
      lapply(
        history$values,
        function(values) {
          values[i]
        }
      )
    }
  )
  fans <- vapply(rows, .oba_source_own_fan, FALSE)
  proof <- vapply(rows, function(row) row[["operating_status"]], 0)
  enabled <- parameters$wire[["require_run_proof"]] >= 0.5
  proven <- !enabled | (!is.na(proof) & proof > 0.05)
  capture <- if (diagnostics) {
    .oba_source_capture(profile, nrow(input))
  } else {
    NULL
  }
  states <- NULL
  ready <- rep(NA, length(rows))
  id <- profile$sourceRuleId
  known <- rep(TRUE, length(rows))
  if (id == "FC4") {
    states <- .oba_source_fc4(history, rows, fans, proven, parameters)
    raw <- states$raw
    known <- states$known
    active <- proven
    running <- !is.na(fans) & fans & known & states$on
  } else {
    active <- !is.na(fans) & proven
    running <- !is.na(fans) & fans
    ready <- .oba_source_ready(fans, id, parameters)
    raw <- logical(length(rows))
    for (i in seq_along(rows)) {
      raw[i] <- tryCatch(
        proven[i] && ready[i] && .oba_source_predicate(
          id,
          rows[[i]],
          parameters,
          if (diagnostics) {
            list(state = capture, index = i)
          } else {
            NULL
          }

        ),
        oba_source_error = function(error) {
          .oba_source_error(error$code, error$message, paste0("/rows/", i - 1))
        }
      )
    }
  }
  holds <- history$holds
  holds[!known] <- 0
  confirmed <- .oba_source_confirm(raw, holds, history$gaps, parameters)
  own_bound <- any(
    vapply(
      rows,
      function(row) {
        !is.na(row[["supply_fan_operating_status"]]) || !is.na(row[["supply_fan_command"]])
      },
      FALSE
    )
  )
  no_proof <- (enabled && all(is.na(proof))) || !own_bound
  summaries <- .oba_source_summary(holds, active, confirmed, running, no_proof)
  result <- list(
    profileId = "openfdd-postgres-16b34032-v1",
    raw = as.list(raw),
    confirmed = as.list(confirmed),
    summary = summaries$summary,
    sourceSummary = summaries$sourceSummary

  )
  if (diagnostics) {
    result <- .oba_source_diagnostics(
      result,
      capture,
      profile,
      parameters,
      params,
      history,
      fans,
      proven,
      active,
      ready,
      holds,
      confirmed,
      running,
      no_proof,
      states

    )
  }
  result
}

.oba_source_run <- function(rule_id, input, params = list(), root = NULL) {
  .oba_source_fold(rule_id, input, params, root, FALSE)
}

.oba_source_with_diagnostics <- function(rule_id, input, params = list(), root = NULL) {
  .oba_source_fold(rule_id, input, params, root, TRUE)
}
