test_that(
  "source primitives retain exact coefficient scale and rounding",
  {
    n <- .oba_source_num_parse
    text <- .oba_source_num_text
    expect_identical(text(.oba_source_num_add(n("0.10"), n("0.20"))), "0.30")
    expect_identical(text(.oba_source_num_div(n("1.0"), n("6.0"))), "0.16666666666666666667")
    expect_identical(text(.oba_source_num_sqrt(n("0.05"))), "0.22360679774997897")
    expect_identical(text(.oba_source_num_round(n("-1.25"), 1)), "-1.3")
    expect_identical(text(.oba_source_num_round(n("1250"), -2)), "1300")
    expect_identical(text(n("000.1000")), "0.1000")
    expect_error(n("1_000"), class = "oba_source_error")
    expect_error(n("١.٢"), class = "oba_source_error")
    expect_error(n("1e000000"), class = "oba_source_error")
    expect_error(.oba_source_num_sqrt(n("-1")), class = "oba_source_error")
    expect_error(.oba_source_num_div(n("1"), n("0")), class = "oba_source_error")
  }
)

test_that(
  "source formatter follows pinned repr rather than R display options",
  {
    path <- system.file(
      "openfdd-profile",
      "literal-text-controls.json",
      package = "openbuildinganalytics"
    )
    cases <- jsonlite::fromJSON(path, simplifyVector = FALSE)$cases
    for (case in cases) {
      literal <- .oba_source_literal(case$value)
      expect_identical(literal$text, case$text)
      expect_identical(literal$kind, case$kind)
    }
    expect_identical(
      .oba_source_literal(as.numeric("0.30000000000000004"))$text,
      "0.30000000000000004"
    )
    expect_identical(.oba_source_literal(4.94065645841247e-324)$text, "5e-324")
    expect_identical(.oba_source_literal(1e+20)$text, "100000000000000000000")
    expect_identical(.oba_source_literal(-0)$text, "0")
  }
)

test_that(
  "source clocks retain microseconds and strict UTC calendars",
  {
    clock <- function(value) .oba_source_big_text(.oba_source_clock(value))
    expect_identical(clock("1970-01-01T00:00:00Z"), "0")
    expect_identical(clock("1969-12-31T23:59:59.999999Z"), "-1")
    expect_identical(clock("0001-01-01T00:00:00Z"), "-62135596800000000")
    expect_identical(clock("9999-12-31T23:59:59.999999Z"), "253402300799999999")
    expect_identical(clock("2000-02-29T00:00:00Z"), "951782400000000")
    expect_identical(clock("2026-01-01T00:00:00.000001Z"), "1767225600000001")
    for (
      value in list(
        TRUE,
        NA_real_,
        1e+12,
        "1900-02-29T00:00:00Z",
        "2026-01-01T00:00:00.000000001Z",
        "2026-01-01T00:00:00-0500junkZ",
        "2026-01-01T00:00:00.١Z",
        "2026-01-01T00:00:00"

      )
    ) {
      expect_error(.oba_source_clock(value), class = "oba_source_error")
    }
    tick <- .oba_source_big("12884901888015625")
    expect_identical(.oba_source_hex(.oba_source_seconds(tick)), "4208000000002000")
  }
)

test_that(
  "source parameters are finite numeric and exact immutable SI bindings",
  {
    registry <- .oba_source_registry()
    profile <- .oba_source_profile("openfdd.fc1", registry)
    for (
      params in list(
        FALSE,
        list(pressureError = TRUE),
        list(pressureError = "1"),
        list(pressureError = Inf),
        list(pressureError = -1),
        list(unknown = 1),
        list(pollSeconds = 86401),
        list(pollSeconds = 0)

      )
    ) {
      expect_error(.oba_source_parameters(profile, params, registry), class = "oba_source_error")
    }
    p <- .oba_source_parameters(
      .oba_source_profile("openfdd.fc8", registry),
      list(
        mixTolerance = 2,
        supplyTolerance = 5,
        mixedAirError = 3,
        supplyAirError = 4

      ),
      registry
    )
    expect_identical(p$wire[["eps_mat"]], 3)
    expect_identical(p$wire[["eps_sat"]], 4)
  }
)

test_that(
  "source raw null is not measured zero and suppression is source-specific",
  {
    frame <- data.frame(
      timestamp_utc = c("2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"),
      discharge_air_static_pressure = c(100, NA),
      discharge_air_static_pressure_setpoint = 250,
      supply_fan_speed_command = 100,
      supply_fan_operating_status = 1,
      operating_status = 1

    )
    result <- .oba_source_run("openfdd.fc1", frame, list(confirmationSeconds = 0))
    expect_identical(result$raw, list(TRUE, FALSE))
    expect_equal(result$summary$faultSeconds, 60)
    expect_equal(result$summary$coveredSeconds, 60)
    frame$supply_fan_operating_status <- NA_real_
    result <- .oba_source_with_diagnostics("openfdd.fc1", frame, list(confirmationSeconds = 0))
    expect_identical(result$summary$reason, "source_no_run_proof")
    expect_identical(
      result$sourceExecution$heldTotalsMicroseconds$unsuppressedCovered,
      "60000000"

    )
    expect_identical(result$sourceExecution$heldTotalsMicroseconds$covered, "0")
  }
)

test_that(
  "source metadata cannot rewire immutable roles and controls",
  {
    path <- testthat::test_path("fixtures", "openfdd-card-fc1.json")
    original <- jsonlite::fromJSON(path, simplifyVector = FALSE)
    registry <- .oba_source_registry()
    profile <- .oba_source_profile("openfdd.fc1", registry)
    expect_invisible(.oba_source_card(original, profile))
    reordered <- original
    reordered$pipeline$profile <- reordered$pipeline$profile[c(3, 1, 2)]
    expect_invisible(.oba_source_card(reordered, profile))
    for (
      mutation in c(
        "required-missing",
        "required-unknown",
        "required-duplicate",
        "optional-missing",
        "optional-unknown",
        "optional-duplicate",
        "role-unit",
        "parameter-default",
        "parameter-min",
        "parameter-max",
        "parameter-unit",
        "parameter-duplicate",
        "unknown-parameter",
        "source-id",
        "profile-id",
        "poll-binding",
        "mixed-stages"

      )
    ) {
      card <- original
      kind <- if (startsWith(mutation, "optional")) {
        "optional"
      } else {
        "required"
      }
      if (grepl("^(required|optional)-", mutation)) {
        change <- sub("^[^-]+-", "", mutation)
        if (change == "missing") {
          card$roles[[kind]][[1]] <- NULL
        }
        if (change == "unknown") {
          card$roles[[kind]][[1]]$name <- "not_this_role"
        }
        if (change == "duplicate") {
          card$roles[[kind]][[2]]$name <- card$roles[[kind]][[1]]$name
        }
      } else if (mutation == "role-unit") {
        card$roles$required[[1]]$unit <- "kPa"
      } else if (mutation == "parameter-default") {
        card$parameters[[1]]$default <- 1
      } else if (mutation == "parameter-min") {
        card$parameters[[1]]$min <- -1
      } else if (mutation == "parameter-max") {
        card$parameters[[1]]$max <- 1
      } else if (mutation == "parameter-unit") {
        card$parameters[[1]]$unit <- "min"
      } else if (mutation == "parameter-duplicate") {
        card$parameters[[2]]$name <- card$parameters[[1]]$name
      } else if (mutation == "unknown-parameter") {
        card$parameters[[1]]$name <- "literal_bypass"
      } else if (mutation == "source-id") {
        card$pipeline$profile$sourceRuleId <- "FC2"
      } else if (mutation == "profile-id") {
        card$pipeline$profile$id <- "future"
      } else if (mutation == "poll-binding") {
        card$pipeline$profile$pollSecondsParameter <- "confirmationSeconds"
      } else {
        card$pipeline$confirmation <- list(secondsParameter = "confirmationSeconds")
      }
      expect_error(.oba_source_card(card, profile), class = "oba_source_error", info = mutation)
    }
  }
)

test_that(
  "source CSV preserves numeric neighbors and rejects non-ASCII evidence",
  {
    path <- tempfile(fileext = ".csv")
    on.exit(unlink(path), add = TRUE)
    writeLines(
      c(
        "timestamp_utc,x",
        "2026-01-01T00:00:00Z,10",
        "2026-01-01T00:01:00Z,1_000",
        "2026-01-01T00:02:00Z,١.٢",
        "2026-01-01T00:03:00Z,1.2e1"

      ),
      path
    )
    expect_identical(.oba_source_csv(path)$x, c(10, NA_real_, NA_real_, 12))
    writeBin(c(charToRaw("timestamp_utc,x\n"), as.raw(255)), path)
    expect_error(.oba_source_csv(path), class = "oba_source_error")
  }
)

test_that(
  "source requires columns but nullable cells keep literal CASE semantics",
  {
    frame <- data.frame(
      timestamp_utc = c("2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"),
      mixed_air_temperature = 5,
      return_air_temperature = 20,
      outdoor_air_intake_temperature = 10,
      supply_fan_command = NA_real_,
      supply_fan_operating_status = 1,
      operating_status = 1

    )
    result <- .oba_source_run("openfdd.fc2", frame, list(confirmationSeconds = 0))
    expect_identical(result$raw, list(TRUE, TRUE))
    missing <- frame
    missing$supply_fan_command <- NULL
    missing$timestamp_utc <- c("bad", "bad")
    expect_error(.oba_source_run("openfdd.fc2", missing), class = "oba_source_error")
    missing <- frame
    missing$timestamp_utc <- rep("2026-01-01T00:00:00Z", 2)
    expect_error(.oba_source_run("openfdd.fc2", missing), class = "oba_source_error")
    for (value in list(TRUE, "5", Inf)) {
      invalid <- frame
      invalid$mixed_air_temperature <- rep(value, 2)
      result <- .oba_source_run("openfdd.fc2", invalid, list(confirmationSeconds = 0))
      expect_identical(result$raw, list(FALSE, FALSE))
      expect_identical(result$summary$status, "pass")
    }
  }
)


test_that(
  "unrepresentable source arithmetic returns no assessment",
  {
    frame <- data.frame(
      timestamp_utc = c("2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"),
      mixed_air_temperature = 1e308,
      outdoor_air_intake_temperature = -1e308,
      outdoor_air_intake_damper_position_command = 100,
      cooling_valve_position_command = 100,
      supply_fan_operating_status = 1,
      supply_fan_command = 1,
      operating_status = 1
    )
    expect_error(.oba_source_run("openfdd.fc10", frame), class = "oba_source_error")
    frame$mixed_air_temperature <- 20
    frame$return_air_temperature <- 30
    frame$outdoor_air_intake_temperature <- 10
    frame$terminal_unit_discharge_air_total_volume_flow_rate <- 1e305
    expect_error(
      .oba_source_run(
        "openfdd.fc6",
        frame,
        list(designMinimumOutdoorAirFlow = 5e-324, pollSeconds = 3600)
      ),
      class = "oba_source_error"
    )
  }
)


test_that("source codec preserves integer operations before numeric promotion", {
  expect_error(.oba_source_rss(50000, 0.1), class = "oba_source_error")
  expect_error(.oba_source_rss(0.1, 50000), class = "oba_source_error")
  limit <- .oba_source_coefficient_limit()
  expect_identical(.oba_source_num(limit)$c, limit)
  expect_error(
    .oba_source_num(.oba_source_big_add(limit, .oba_source_big("1"))),
    class = "oba_source_error"
  )
  token <- paste0("0.", strrep("0", 16999), "1e17000")
  expect_identical(.oba_source_num_text(.oba_source_num_parse(token)), "1")
})


test_that("source CSV record widths cannot be silently padded or inferred", {
  path <- tempfile(fileext = ".csv")
  on.exit(unlink(path), add = TRUE)
  for (record in c("2026-01-01T00:00:00Z", "2026-01-01T00:00:00Z,1,2")) {
    writeLines(c("timestamp_utc,x", record), path)
    expect_error(.oba_source_csv(path), class = "oba_source_error")
  }
  writeLines(c("timestamp_utc,x", '"2026-01-01T00:00:00Z",1'), path)
  expect_identical(.oba_source_csv(path)$x, 1)
})

test_that("source corpus custody detects added removed and modified files", {
  root <- tempfile("oba-source-membership-")
  directory <- file.path(root, "rules/openfdd/fc1/vectors/hand")
  dir.create(directory, recursive = TRUE)
  on.exit(unlink(root, recursive = TRUE), add = TRUE)
  path <- file.path(directory, "case.json")
  writeLines("{}", path)
  before <- .oba_source_corpus_fingerprint(root)
  extra <- file.path(directory, "expected.json")
  writeLines("{}", extra)
  expect_false(identical(before, .oba_source_corpus_fingerprint(root)))
  unlink(extra)
  expect_identical(before, .oba_source_corpus_fingerprint(root))
  writeLines('{"changed":true}', path)
  expect_false(identical(before, .oba_source_corpus_fingerprint(root)))
  unlink(path)
  expect_false(identical(before, .oba_source_corpus_fingerprint(root)))
})


test_that("complex values never become real source evidence", {
  expect_true(is.na(.oba_source_cell(1 + 2i)))
  expect_error(.oba_source_finite(1 + 2i), class = "oba_source_error")
  registry <- .oba_source_registry()
  profile <- .oba_source_profile("openfdd.fc1", registry)
  parameter <- tryCatch(
    .oba_source_parameters(profile, list(pressureError = 1 + 2i), registry),
    oba_source_error = identity
  )
  expect_identical(parameter$code, "invalid_parameter")
  clock <- tryCatch(.oba_source_clock(1 + 2i), oba_source_error = identity)
  expect_identical(clock$code, "invalid_number")
  expect_error(.oba_source_num("1", 1 + 2i), class = "oba_source_error")
  expect_error(.oba_source_num_round(.oba_source_num("1"), 1 + 2i), class = "oba_source_error")
})
