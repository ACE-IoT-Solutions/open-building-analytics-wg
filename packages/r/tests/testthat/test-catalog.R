test_that("catalog dispatch preserves exact staged or admitted AIRCx capability batches", {
  native <- oba_rules()
  catalog <- oba_catalog()
  apar <- sprintf("apar.r%02d", 1:28)
  vpacc <- paste0("vpacc.", c("airflow", "zone-temperature", "reheat-differential"))
  aircx <- c(
    "aircx.air.high-duct-pressure",
    "aircx.air.high-sat",
    "aircx.air.low-duct-pressure",
    "aircx.air.low-sat",
    "aircx.air.no-pressure-target-reset",
    "aircx.air.no-sat-target-reset",
    "aircx.air.unoccupied-fan-operation",
    "aircx.econ.excess-outdoor-intake",
    "aircx.econ.insufficient-economizing",
    "aircx.econ.insufficient-outdoor-intake",
    "aircx.econ.temperature-sensor-inconsistency",
    "aircx.econ.unnecessary-economizing",
    "aircx.hw.high-loop-pressure",
    "aircx.hw.high-supply-water-temperature",
    "aircx.hw.low-water-delta-t",
    "aircx.hw.no-loop-pressure-target-reset",
    "aircx.hw.no-supply-water-target-reset"
  )
  expect_length(aircx, 17L)
  cards <- lapply(aircx, oba_describe)
  statuses <- vapply(cards, function(card) card$implementations$r$status, "")
  staged <- identical(statuses, rep("not_implemented", 17L)) &&
    all(vapply(cards, function(card) is.null(card$implementations$r$path), FALSE))
  admitted <- identical(statuses, rep("implemented", 17L)) &&
    all(vapply(cards, function(card) {
      identical(card$implementations$r$path, "packages/r/R/aircx-api.R")
    }, FALSE))
  expect_true(staged || admitted, info = "AIRCx admission must be one exact complete batch")
  groups <- rep(c("airside", "economizer", "hot-water"), c(7L, 5L, 5L))
  for (i in seq_along(aircx)) {
    expect_identical(cards[[i]]$pipeline$aircx, list(
      policyId = "oba-aircx-pnnl27338-corrected-v1", conditionId = aircx[i], groupId = groups[i]
    ))
    expect_true(cards[[i]]$implementations$r$expressible)
    expect_null(cards[[i]]$implementations$r$reason)
  }
  unavailable_aircx <- if (admitted) character() else aircx
  cw3 <- paste0("openfdd.", c("cw-fan-1", "cw-apr-1", "cw-opt-1"))
  expect_length(catalog, 127L)
  unitary <- c(sprintf("g36.fcu.fc%02d", 1:5), sprintf("g36.szvav.fc%02d", 2:15))
  screening <- paste0("openfdd.", c(
    "ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1"
  ))
  screening_cards <- lapply(screening, oba_describe)
  screening_statuses <- vapply(screening_cards, function(card) card$implementations$r$status, "")
  screening_staged <- identical(screening_statuses, rep("not_implemented", 6L)) &&
    all(vapply(screening_cards, function(card) is.null(card$implementations$r$path), FALSE))
  screening_admitted <- identical(screening_statuses, rep("implemented", 6L)) &&
    all(vapply(screening_cards, function(card) {
      identical(card$implementations$r$path, "packages/r/R/screening-engine.R")
    }, FALSE))
  expect_true(screening_staged || screening_admitted,
    info = "Screening admission must be one exact complete batch"
  )
  unavailable_screening <- if (screening_admitted) character() else screening
  economizer <- paste0("openfdd.econ-", 1:6)
  reset_trim <- paste0("openfdd.", c("reset-1", "trim-1"))
  schedule <- paste0("openfdd.", c("sched-1", "sched-247", "sched-motor-offhrs", "short-cycle"))
  closed_source_batch <- function(ids) {
    records <- lapply(ids, oba_describe)
    statuses <- vapply(records, function(card) card$implementations$r$status, "")
    staged <- all(statuses == "not_implemented") &&
      all(vapply(records, function(card) is.null(card$implementations$r$path), FALSE))
    active <- all(statuses == "implemented") && all(vapply(seq_along(ids), function(i) {
      capability <- records[[i]]$implementations$r
      identical(capability$path, paste0("packages/r/R/", sub("^openfdd[.]", "", ids[i]), ".R")) &&
        identical(capability$expressible, TRUE) && "reason" %in% names(capability) &&
        is.null(capability$reason)
    }, FALSE))
    expect_true(staged || active,
                info = "New source admission requires a closed exact six-card batch")
    if (active) ids else character()
  }
  active_economizer <- closed_source_batch(economizer)
  active_schedule_reset <- closed_source_batch(c(schedule, reset_trim))
  unavailable_economizer <- setdiff(economizer, active_economizer)
  unavailable_schedule_reset <- setdiff(c(schedule, reset_trim), active_schedule_reset)
  expected_count <- (if (admitted) 79L else 62L) + (if (screening_admitted) 6L else 0L) +
    length(active_economizer) + length(active_schedule_reset)
  expect_length(native, expected_count)
  expect_setequal(
    setdiff(catalog, native),
    c(
      "openfdd.oa-1", "openfdd.chw-1", cw3, unitary, unavailable_screening, unavailable_aircx,
      unavailable_economizer, unavailable_schedule_reset,
      "openfdd.util-interval", "openfdd.util-monthly", "openfdd.vav-2",
      "openfdd.zone-co2-hi", "openfdd.zone-rh", "openfdd.zone-temp-sp"
    )
  )
  for (id in cw3) {
    card <- oba_describe(id)
    capability <- card$implementations$r
    expect_identical(card$specVersion, "0.7.0")
    expect_identical(capability$status, "not_implemented")
    expect_null(capability$path)
    selected <- capability$profiles[["openfdd-condenser-water-pandas-16b34032-v1"]]
    expect_identical(selected$status, "not_implemented")
    expect_null(selected$path)
    expect_identical(selected$outputContractId, "oba-cw3-primary-source-samples-v1")
    expect_error(oba_run(id, stop("payload forced"), stop("params forced")),
      class = "oba_not_implemented"
    )
  }
  expect_true(all(native %in% catalog))
  expect_true(all(apar %in% native))
  expect_true(all(vpacc %in% native))
  expect_setequal(intersect(native, aircx), if (admitted) aircx else character())
  if (admitted) {
    for (id in aircx) {
      expect_error(
        oba_run(id, stop("frame forced"), stop("parameters forced")),
        class = "oba_aircx_batch_only"
      )
    }
  }
  unavailable_batch <- c(unavailable_aircx, unavailable_economizer,
                         unavailable_schedule_reset, "openfdd.chw-1", cw3)
  for (id in unavailable_batch) {
    card <- oba_describe(id)
    expect_identical(card$implementations$r$status, "not_implemented")
    expect_error(oba_run(id, NULL, list(bad = TRUE)), class = "oba_not_implemented")
  }
  for (id in sprintf("openfdd.fc%d", 1:15)) {
    card <- oba_describe(id)
    expect_identical(card$pipeline$profile$id, "openfdd-postgres-16b34032-v1")
    expected <- if (.oba_r_admitted(card)) {
      "oba_source_error"
    } else {
      "oba_not_implemented"
    }
    expect_error(oba_run(id, NULL, list(), streaming = TRUE), class = expected)
  }
})


test_that("APAR0.4 metadata admits only qualified native R batch dispatch", {
  for (id in sprintf("apar.r%02d", 1:28)) {
    card <- oba_describe(id)
    expect_identical(card$specVersion, "0.4.0")
    expect_identical(card$pipeline$apar$policyId, "oba-apar-table-v1")
    expect_identical(card$implementations$r$status, "implemented")
    expect_identical(card$implementations$r$path, "packages/r/R/apar-api.R")
    error <- tryCatch(oba_run(id, NULL, list(bad = TRUE)), oba_apar_error = identity)
    expect_identical(error$code, "invalid_configuration")
    expect_identical(error$path, "/parameters/bad")
    error <- tryCatch(oba_run(id, NULL, streaming = TRUE), oba_apar_error = identity)
    expect_identical(error$code, "unsupported_streaming")
    expect_identical(error$path, "/streaming")
  }
})


test_that("VPACC metadata admits only the dedicated batch API", {
  for (id in paste0("vpacc.", c("airflow", "zone-temperature", "reheat-differential"))) {
    card <- oba_describe(id)
    expect_identical(card$pipeline$vpacc$policyId, "oba-vpacc-6964-corrected-60s-v1")
    expect_identical(card$implementations$r$status, "implemented")
    expect_identical(card$implementations$r$path, "packages/r/R/vpacc-api.R")
    expect_error(oba_run(id, stop("frame forced"), stop("params forced")),
      class = "oba_vpacc_batch_only"
    )
    expect_error(oba_run_with_diagnostics(id, stop("frame forced")),
      class = "oba_vpacc_batch_only"
    )
  }
})


test_that("unitary metadata refuses before input or conditional binding preprocessing", {
  ids <- c(sprintf("g36.fcu.fc%02d", 1:5), sprintf("g36.szvav.fc%02d", 2:15))
  for (id in ids) {
    card <- oba_describe(id)
    expect_identical(card$pipeline$unitary$policyId, "oba-g36-fcu-sz-60s-v1")
    expect_identical(card$implementations$r$status, "not_implemented")
    expect_error(oba_run(id, NULL, list(bad = TRUE)), class = "oba_not_implemented")
  }
})


test_that("screening metadata and batch gates precede caller input", {
  ids <- paste0("openfdd.", c(
    "ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1"
  ))
  for (id in ids) {
    card <- oba_describe(id)
    expect_identical(card$specVersion, "0.4.0")
    expect_identical(
      card$pipeline$sourceScreening$id,
      "openfdd-ahu-screening-postgres-16b34032-v1"
    )
    if (.oba_r_admitted(card)) {
      expect_identical(card$implementations$r$status, "implemented")
      expect_identical(card$implementations$r$path, "packages/r/R/screening-engine.R")
      error <- tryCatch(
        oba_run(id, stop("frame forced"), stop("parameters forced"), streaming = TRUE),
        oba_screening_error = identity
      )
      expect_s3_class(error, "oba_screening_error")
      expect_identical(error$code, "unsupported_streaming")
      expect_identical(error$path, "/streaming")
    } else {
      expect_identical(card$implementations$r$status, "not_implemented")
      expect_error(
        oba_run(id, stop("frame forced"), stop("parameters forced")),
        class = "oba_not_implemented"
      )
    }
  }
})


test_that("RESET/TRIM metadata refuses before inspecting poisoned input", {
  for (id in paste0("openfdd.", c("reset-1", "trim-1"))) {
    card <- oba_describe(id)
    expect_identical(card$implementations$python$status, "implemented")
    expect_identical(card$implementations$rust$status, "implemented")
    if (.oba_r_admitted(card)) {
      expect_identical(card$implementations$r$status, "implemented")
      expect_identical(
        card$implementations$r$path,
        paste0("packages/r/R/", sub("^openfdd[.]", "", id), ".R")
      )
      error <- tryCatch(
        oba_run(id, stop("poisoned frame evaluated"), stop("poisoned parameters evaluated")),
        oba_schedule_reset_error = base::identity
      )
      expect_s3_class(error, "oba_schedule_reset_error")
      expect_identical(error$code, "batch_only")
      expect_identical(error$path, "/rule_id")
    } else {
      expect_identical(card$implementations$r$status, "not_implemented")
      expect_false(.oba_r_admitted(card))
      expect_error(
        oba_run(id, stop("poisoned frame evaluated"), list(bad = TRUE)),
        class = "oba_not_implemented"
      )
    }
  }
})
