.oba_ac_associated <- function(id) {
  leaf <- sub("^.*[.]", "", id)
  if (startsWith(id, "aircx.air.")) {
    if (leaf %in% c("low-sat", "high-sat", "no-sat-target-reset")) {
      return(c(
        target = "supplyTemperatureTarget", measurement = "supplyTemperature",
        companion = "supplyTemperatureTracking"
      ))
    }
    if (leaf %in% c("low-duct-pressure", "high-duct-pressure", "no-pressure-target-reset")) {
      return(c(
        target = "ductPressureTarget", measurement = "ductPressure", companion =
          "ductPressureTracking"
      ))
    }
    return(NULL)
  }
  if (startsWith(id, "aircx.hw.")) {
    if (leaf %in% c("high-loop-pressure", "no-loop-pressure-target-reset")) {
      return(c(
        target = "loopPressureTarget", measurement = "loopPressure", companion =
          "loopPressureTracking"
      ))
    }
    return(c(
      target = "supplyWaterTemperatureTarget", measurement =
        "supplyWaterTemperature", companion = "supplyWaterTemperatureTracking"
    ))
  }
  NULL
}

.oba_ac_parameters <- function(config, overrides, data, spec) {
  lexical <- config$lexical
  names <- unlist(spec$parameterNames, use.names = FALSE)
  if (config$proof$kind == "mean-speed") names <- c(names, "operationSpeedThreshold")
  if (identical(config$method, "fixed-high-limit") && "economizerTemperatureMargin" %in% names) {
    names <- c(names, "fixedHighLimitTemperature")
  }
  associated <- .oba_ac_associated(config$id)
  if (spec$resultKind == "window" && !is.null(associated)) {
    target <- config$targets[[associated[["target"]], exact = TRUE]]
    if (!isTRUE(target$absent)) names <- c(names, "trackingAllowance")
  }
  names <- sort(unique(names), method = "radix")
  if (is.null(overrides)) overrides <- .oba_ac_empty_object()
  if (!.oba_ac_object(overrides, lexical)) .oba_ac_error("invalid_configuration", "/parameters")
  check <- .oba_ac_issues(lexical)
  for (key in .oba_ac_keys(overrides, lexical)) {
    if (!.oba_ac_in(key, names, TRUE)) {
      .oba_ac_issue(check, .oba_ac_join("/parameters/", .oba_ac_pointer(key)))
    }
  }
  wire <- evidence <- .oba_ac_empty_object()
  for (name in names) {
    definition <- data$parameters[[name, exact = TRUE]]
    source <- spec$defaultOverridesByGroup[[name, exact = TRUE]]
    if (is.null(source)) source <- definition$sourceDefault
    unit <- definition$sourceUnit
    canonical <- .oba_ac_inverse(source, unit)
    explicit <- .oba_ac_has(overrides, name, lexical)
    if (explicit) {
      canonical <- .oba_ac_number(.oba_ac_get(overrides, name, lexical), lexical)
      bounds <- definition$schemaBounds
      valid <- is.finite(canonical)
      if (valid && !is.null(bounds$minimum)) valid <- canonical >= bounds$minimum
      if (valid && !is.null(bounds$maximum)) valid <- canonical <= bounds$maximum
      if (valid && !is.null(bounds$exclusiveMinimum)) valid <- canonical > bounds$exclusiveMinimum
      if (valid && identical(bounds$type, "integer")) valid <- canonical == floor(canonical)
      if (!valid) {
        .oba_ac_issue(check, paste0("/parameters/", name))
        next
      }
    }
    effective <- tryCatch(.oba_ac_forward(canonical, unit),
      oba_aircx_arithmetic =
        function(error) NULL
    )
    if (is.null(effective)) {
      .oba_ac_issue(check, paste0("/parameters/", name), "unrepresentable_static_value")
      next
    }
    wire[name] <- list(effective)
    evidence[name] <- list(list(
      canonicalValue = canonical, canonicalUnit =
        definition$canonicalUnit,
      nominalSourceValue = source, sourceUnit = unit,
      effectiveWireValue = effective,
      wireHex = .oba_ac_hex(effective), explicitOverride = explicit
    ))
  }
  for (lower in names(wire)) {
    if (!startsWith(lower, "minimum")) next
    upper <- paste0("maximum", substring(lower, 8L))
    if (upper %in% names(wire) && !(wire[[lower]] < wire[[upper]])) {
      .oba_ac_issue(check, paste0("/parameters/", lower))
    }
  }
  for (pair in list(
    c("mixingMaximumSpanSeconds", "mixingWindowSeconds"),
    c("maximumSpanSeconds", "analysisWindowSeconds")
  )) {
    if (all(pair %in% names(wire)) && !(wire[[pair[1L]]] > wire[[pair[2L]]])) {
      .oba_ac_issue(check, paste0("/parameters/", pair[1L]))
    }
  }
  .oba_ac_finish(check)
  list(wire = wire, evidence = evidence, associated = associated)
}
