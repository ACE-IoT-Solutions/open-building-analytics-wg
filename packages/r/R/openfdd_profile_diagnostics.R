.oba_source_capture <- function(profile, count) {
  state <- new.env(parent = emptyenv())
  roles <- as.character(unlist(profile$coalesceZero))
  state$effective <- stats::setNames(
    lapply(roles, function(role) rep(NA_real_, count)),
    roles

  )
  state$provenance <- stats::setNames(
    lapply(
      roles,
      function(role) {
        rep(
          "not_evaluated",
          count

        )
      }
    ),
    roles
  )
  state
}

.oba_source_series <- function(values) {
  lapply(
    values,
    function(value) {
      if (is.na(value)) {
        NULL
      } else {
        as.double(value)
      }
    }
  )
}

.oba_source_hex <- function(value) {
  paste(
    sprintf("%02x", as.integer(writeBin(value, raw(), size = 8, endian = "big"))),
    collapse = ""

  )
}

.oba_source_diagnostics <- function(
  result,
  capture,
  profile,
  p,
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

) {
  series <- list()
  role_series <- list()
  for (role in names(history$values)) {
    key <- paste0("wire.", role)
    series[[key]] <- .oba_source_series(history$values[[role]])
    role_series[[role]] <- key
  }
  reached <- names(capture$effective)[vapply(
    capture$provenance,
    function(origins) {
      any(origins != "not_evaluated")
    },
    FALSE
  )]
  for (role in reached) {
    series[[paste0("effective.", role)]] <- .oba_source_series(capture$effective[[role]])
  }
  series$ownFanOn <- .oba_source_series(fans)
  series$resolvedRunProof <- .oba_source_series(proven)
  series$clockHeldSeconds <- .oba_source_series(history$holds / 1e+06)
  series$proofActive <- .oba_source_series(active)
  series$rowReady <- .oba_source_series(ready)
  series$heldSeconds <- .oba_source_series(holds / 1e+06)
  if (!is.null(states)) {
    series$operatingState <- .oba_source_series(states$states)
    for (i in 1:4) {
      series[[c(
        "entriesMinOA",
        "entriesEconomizer",
        "entriesMechanical",
        "entriesHeating"
      )[i]]] <- .oba_source_series(
        states$counts[
          ,
          i
        ]
      )
    }
    series$modeKnown <- .oba_source_series(states$known)
    series$modeOn <- .oba_source_series(states$on)
  }
  wire_parameters <- list()
  for (meta in profile$parameters) {
    key <- meta$wireKey
    if (key == "poll_seconds argument") {
      next
    }
    value <- p$wire[[key]]
    literal <- .oba_source_literal(value)
    wire_parameters[[key]] <- list(
      value = value,
      literalText = literal$text,
      literalKind = literal$kind
    )
  }
  total <- function(mask) .oba_source_big_text(.oba_source_sum_ticks(holds, mask))
  covered <- total(rep(TRUE, length(holds)))
  activity <- total(active)
  fault <- total(confirmed)
  count <- length(running)
  below <- count > 0 && sum(running) / count * 100 < 5
  canonical_keys <- if (is.null(params)) {
    character()
  } else {
    names(params)
  }
  if (is.null(canonical_keys)) {
    canonical_keys <- character()
  }
  fixed_literals <- list(fanProofThreshold = 0.05, clockMaxGapSeconds = 3600)
  if (profile$sourceRuleId == "FC4") {
    fixed_literals <- c(
      fixed_literals,
      list(
        modeMaxAgeSeconds = 3600,
        hourBucketSeconds = 3600,
        coolingStateThreshold = 0.1,
        damperStateThreshold = 0.5,
        heatingStateThreshold = 0

      )
    )
  }
  if (length(profile$coalesceZero)) {
    fixed_literals$sourceCoalesceZero <- 0
  }
  execution <- list(
    version = "oba-source-execution-v1",
    profileId = result$profileId,
    adapterId = "oba-si-to-openfdd-16b34032-v1",
    sourceCommit = "16b34032255f76fc4ff527c094c1b63f6f7085bd",
    registrySha256 = "98c7a79a737e4007161885124b1c82629a5ae1ab4c02ac950c6cc622222b2bd6",
    clockMicroseconds = as.list(vapply(history$ticks, .oba_source_big_text, "")),
    clockUnixSecondsFloat64Hex = as.list(
      vapply(
        history$ticks,
        function(tick) {
          .oba_source_hex(.oba_source_seconds(tick))
        },
        ""
      )
    ),
    explicitCanonicalOverrideKeys = as.list(sort(canonical_keys, method = "radix")),
    explicitWireOverrideKeys = as.list(
      sort(
        setdiff(p$explicit, "poll_seconds argument"),
        method = "radix"

      )
    ),
    pollSeconds = p$poll,
    pollSecondsExplicit = "pollSeconds" %in%
      canonical_keys,
    wireParameters = wire_parameters,
    confirmationThreshold = list(
      value = p$confirmation_value,
      literalText = p$confirmation_literal$text,
      literalKind = p$confirmation_literal$kind

    ),
    fixedConstants = p$fixed,
    fixedSourceLiterals = fixed_literals,
    wireInputSeries = role_series,
    operandProvenance = lapply(capture$provenance[reached], as.list),
    suppression = list(
      noRunProof = no_proof,
      insufficientRunningSamples = below,
      runningSamples = sum(running),
      sampleCount = count,
      runningSamplePercent = if (count) sum(running) / count * 100 else NULL

    ),
    heldTotalsMicroseconds = list(
      unsuppressedCovered = covered,
      unsuppressedActive = activity,
      unsuppressedConfirmed = fault,
      covered = if (no_proof) "0" else covered,
      active = if (no_proof) "0" else activity,
      fault = if (no_proof || below) "0" else fault

    )

  )
  result$diagnostics <- series
  result$sourceExecution <- execution
  result
}
