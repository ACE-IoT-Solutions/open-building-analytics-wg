.oba_source_registry <- function(root = NULL) {
  path <- if (is.null(root)) {
    system.file("openfdd-profile", "bindings.json", package = "openbuildinganalytics")
  } else {
    file.path(root, "packages/r/inst/openfdd-profile/bindings.json")
  }
  if (
    !nzchar(path) || !file.exists(path) || digest::digest(file = path, algo = "sha256") !=
      "98c7a79a737e4007161885124b1c82629a5ae1ab4c02ac950c6cc622222b2bd6"
  ) {
    .oba_source_error(
      "invalid_profile_binding",
      "Packaged source binding differs from immutable pin"
    )
  }
  jsonlite::fromJSON(path, simplifyVector = FALSE)
}

.oba_source_profile <- function(rule_id, registry) {
  if (!is.character(rule_id) || length(rule_id) != 1 || is.na(rule_id)) {
    .oba_source_error("unsupported_profile", "Expected an immutable source rule ID")
  }
  for (profile in registry$rules) {
    if (profile$cardId == rule_id) {
      return(profile)
    }
  }
  .oba_source_error("unsupported_profile", "Unknown immutable source rule", "/ruleId")
}

.oba_source_parameters <- function(profile, params, registry) {
  if (is.null(params)) {
    params <- list()
  }
  if (
    !is.list(
      params
    ) || (
      length(params) && (
        is.null(names(params)) || any(!nzchar(names(params))) ||
          anyDuplicated(names(params))
      )
    )
  ) {
    .oba_source_error(
      "invalid_parameter",
      "Expected uniquely named numeric overrides",
      "/params"

    )
  }
  controls <- profile$parameters
  wire <- numeric()
  for (meta in controls) {
    if (meta$wireKey != "poll_seconds argument") {
      wire[meta$wireKey] <- meta$source$default
    }
  }
  poll <- controls$pollSeconds$canonicalDefault
  explicit <- character()
  for (key in names(params)) {
    if (!key %in% names(controls)) {
      .oba_source_error(
        "invalid_parameter",
        "Unknown canonical control",
        paste0(
          "/params/",
          key

        )
      )
    }
    meta <- controls[[key]]
    number <- tryCatch(
      .oba_source_finite(params[[key]]),
      oba_source_error = function(error) {
        .oba_source_error("invalid_parameter", error$message, paste0("/params/", key))
      }
    )
    if (number < meta$canonicalMin || number > meta$canonicalMax) {
      .oba_source_error(
        "invalid_parameter",
        "Canonical control outside bounds",
        paste0("/params/", key)

      )
    }
    original <- number
    if (meta$adapter == "multiply1000") {
      number <- number * 1000
    }
    if (meta$adapter == "divide60") {
      number <- number / 60
    }
    if (
      !is.finite(number) || (original != 0 && number == 0) || number < meta$source$min ||
        number > meta$source$max
    ) {
      .oba_source_error(
        "invalid_parameter",
        "Wire conversion/bounds refusal",
        paste0(
          "/params/",
          key

        )
      )
    }
    explicit <- c(explicit, meta$wireKey)
    if (key == "pollSeconds") {
      poll <- number
    } else {
      wire[meta$wireKey] <- number
    }
  }
  if ("mix_tol" %in% explicit) {
    for (
      key in c(
        "eps_mat",
        "eps_oat",
        "eps_rat",
        "eps_sat",
        "eps_ccet",
        "eps_cclt",
        "eps_hcet",
        "eps_hclt"

      )
    ) {
      if (!key %in% explicit) {
        wire[key] <- wire[["mix_tol"]]
      }
    }
  }
  if ("supply_tol" %in% explicit && !"eps_sat" %in% explicit) {
    wire["eps_sat"] <- wire[["supply_tol"]]
  }
  constants <- utils::modifyList(registry$runtimeDefaults, profile$internalConstants)
  mode_minutes <- max(constants$MODE_DELAY_MIN, constants$STARTUP_DELAY_MIN)
  confirmation_value <- wire[["confirm_min"]] * 60
  confirmation_literal <- .oba_source_literal(confirmation_value)
  confirmation <- confirmation_literal$numeric
  threshold <- NULL
  source <- profile$sourceRuleId
  if (source == "FC1") {
    threshold <- .oba_source_num_float(
      .oba_source_num_sub(
        .oba_source_num_parse("100.0"),
        .oba_source_literal(wire[["eps_vfd_spd"]])$numeric

      )
    )
  }
  pairs <- switch(
    source,
    FC8 = c("eps_sat", "eps_mat"),
    FC10 = c("eps_mat", "eps_oat"),
    FC14 = c("eps_ccet", "eps_cclt"),
    FC15 = c("eps_hcet", "eps_hclt"),
    NULL

  )
  if (!is.null(pairs)) {
    threshold <- .oba_source_rss(
      wire[[pairs[1]]],
      wire[[pairs[2]]],
      if (
        source %in%
          c("FC14", "FC15")
      ) {
        wire[["delta_supply_fan"]]
      } else {
        NULL
      }
    )
  }
  list(
    wire = wire,
    explicit = explicit,
    confirmation = confirmation,
    threshold = threshold,
    mode_rows = max(
      1,
      ceiling(
        mode_minutes * 60 / poll
      )
    ),
    startup_rows = max(
      1,
      ceiling(
        constants$STARTUP_DELAY_MIN *
          60 / poll
      )
    ),
    poll = poll,
    confirmation_value = confirmation_value,
    confirmation_literal = confirmation_literal,
    fixed = profile$internalConstants

  )
}

.oba_source_card <- function(card, profile) {
  pipeline <- list(
    profile = list(
      id = "openfdd-postgres-16b34032-v1",
      sourceRuleId = profile$sourceRuleId,
      pollSecondsParameter = "pollSeconds"

    )
  )
  if (
    !is.list(card) || !identical(card$id, profile$cardId) ||
      !identical(card$family, "openfdd") || !is.list(card$pipeline) ||
      length(card$pipeline) != 1 || !identical(names(card$pipeline), "profile")
  ) {
    .oba_source_error("invalid_card", "Immutable source profile binding differs")
  }
  header <- card$pipeline$profile
  fields <- names(pipeline$profile)
  valid <- is.list(header) && length(header) == length(fields) &&
    !anyDuplicated(names(header)) && setequal(names(header), fields)
  if (valid) {
    valid <- all(vapply(
      fields,
      function(field) identical(header[[field]], pipeline$profile[[field]]),
      FALSE
    ))
  }
  if (!valid) .oba_source_error("invalid_card", "Immutable source profile binding differs")
  if (!is.list(card$roles)) {
    .oba_source_error("invalid_card", "Malformed role bindings")
  }
  for (kind in c("required", "optional")) {
    expected <- unlist(
      profile[[if (kind == "required") {
        "requiredColumns"
      } else {
        "optionalColumns"
      }]]
    )
    roles <- card$roles[[kind]]
    if (!is.list(roles)) {
      .oba_source_error("invalid_card", "Malformed role inventory")
    }
    names <- vapply(
      roles,
      function(role) {
        if (
          is.list(role) && is.character(role$name) && length(role$name) == 1 &&
            !is.na(role$name)
        ) {
          role$name
        } else {
          ""
        }
      },
      ""
    )
    if (
      length(roles) != length(expected) || anyDuplicated(names) || !setequal(
        names,
        expected

      )
    ) {
      .oba_source_error("invalid_card", "Role inventory differs from immutable binding")
    }
    for (role in roles) {
      if (
        !identical(
          role$unit,
          profile$operands[[paste0("wire.", role$name)]]$canonicalUnit
        )
      ) {
        .oba_source_error("invalid_card", "Role SI units differ from immutable binding")
      }
    }
  }
  parameters <- card$parameters
  if (!is.list(parameters)) {
    .oba_source_error("invalid_card", "Malformed parameter inventory")
  }
  names <- vapply(
    parameters,
    function(value) {
      if (
        is.list(
          value
        ) && is.character(value$name) && length(value$name) == 1 && !is.na(value$name)
      ) {
        value$name
      } else {
        ""
      }
    },
    ""
  )
  if (
    length(parameters) != length(profile$parameters) || anyDuplicated(names) || !setequal(
      names,
      names(profile$parameters)

    )
  ) {
    .oba_source_error("invalid_card", "Parameter inventory differs")
  }
  for (parameter in parameters) {
    meta <- profile$parameters[[parameter$name]]
    if (!identical(parameter$unit, meta$canonicalUnit)) {
      .oba_source_error("invalid_card", "Parameter units differ")
    }
    for (field in c("default", "min", "max")) {
      number <- tryCatch(
        .oba_source_finite(parameter[[field]]),
        oba_source_error = function(error) NA_real_
      )
      expected <- meta[[switch(
        field,
        default = "canonicalDefault",
        min = "canonicalMin",
        max = "canonicalMax"

      )]]
      if (is.na(number) || number != expected) {
        .oba_source_error("invalid_card", "Parameter defaults/bounds differ")
      }
    }
  }
  invisible(TRUE)
}
