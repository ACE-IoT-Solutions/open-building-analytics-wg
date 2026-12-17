.oba_screening_candidate <- function(
  rule_id, data, params = list(), screening_binding, root = NULL
) {
  definition <- .oba_s6_definition(rule_id, root)
  p <- .oba_s6_parameters(definition, params)
  binding <- .oba_s6_binding(definition, screening_binding)
  history <- .oba_s6_frame(definition, data, binding)
  .oba_s6_fold_history(rule_id, history, p)
}

.oba_s6_fold_history <- function(rule_id, history, p) {
  rows <- history$rows
  fans <- vapply(rows, .oba_s6_fan, NA)
  three <- rule_id %in% c("openfdd.ahu-ducthi", "openfdd.cmd-1")
  require <- if (three) 0 else p$values$requireRunProof
  no_proof <- FALSE
  if (!three) {
    bound <- any(vapply(rows, function(row) !is.na(row$operating_status), FALSE))
    no_proof <- (require >= 0.5 && !bound) || !any(!is.na(fans))
  }
  raw <- active <- logical(length(rows))
  consecutive <- 0
  for (i in seq_along(rows)) {
    consecutive <- if (isTRUE(fans[i])) consecutive + 1 else 0
    row <- rows[[i]]
    raw[i] <- .oba_s6_raw(rule_id, row, p$values, fans[i], consecutive >= p$startup_rows)
    proof <- row$operating_status
    proven <- require < 0.5 || (!is.null(proof) && !is.na(proof) && proof > 0.05)
    active[i] <- three || (!is.na(fans[i]) && proven)
  }
  confirmed <- .oba_source_confirm(raw, history$holds, history$gaps, p)
  summaries <- .oba_s6_summary(history$holds, active, confirmed, no_proof, three)
  list(
    profileId = "openfdd-ahu-screening-postgres-16b34032-v1",
    raw = as.list(raw), confirmed = as.list(confirmed),
    summary = summaries$summary, sourceSummary = summaries$sourceSummary
  )
}
