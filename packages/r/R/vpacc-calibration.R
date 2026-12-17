.oba_vp_calibration <- function(binding, id, registry, common, lexical = FALSE) {
  path <- "/vpaccBinding/calibration"
  calibration <- .oba_vp_get(binding, "calibration", lexical)
  if (!.oba_vp_object(calibration, lexical)) .oba_vp_error("invalid_calibration", path)
  identities <- list(
    hardwareId = common$hardware, channel = id, errorDefinition = registry$error,
    quantity = registry$quantity, unit = registry$unit, cadenceSeconds = 60
  )
  for (key in names(identities)) {
    value <- .oba_vp_required(calibration, key, "invalid_calibration", path, lexical)
    if (key == "cadenceSeconds") {
      value <- .oba_vp_number(value, lexical)
      valid <- identical(value, identities[[key]])
    } else {
      valid <- .oba_vp_string(value, lexical) && .oba_vp_identity_equal(value, identities[[key]])
    }
    if (!valid) {
      .oba_vp_error("invalid_calibration", .oba_vp_pointer(path, key))
    }
  }
  fields <- c("mu", "sigma", "kPlus", "kMinus", "hPlus", "hMinus")
  numbers <- stats::setNames(vector("list", length(fields)), fields)
  for (key in fields) {
    value <- .oba_vp_required(calibration, key, "invalid_calibration", path, lexical)
    value <- .oba_vp_number(value, lexical)
    bad <- !is.finite(value)
    if (key %in% c("sigma", "hPlus", "hMinus")) bad <- bad || value <= 0
    if (key %in% c("kPlus", "kMinus")) bad <- bad || value < 0
    if (bad) .oba_vp_error("invalid_calibration", .oba_vp_pointer(path, key))
    numbers[[key]] <- value
  }
  provenance <- .oba_vp_required(calibration, "provenance", "invalid_calibration", path, lexical)
  pointer <- paste0(path, "/provenance")
  if (!.oba_vp_object(provenance, lexical)) .oba_vp_error("invalid_calibration", pointer)
  for (key in c("kind", "trainingInterval", "estimator")) {
    value <- .oba_vp_required(provenance, key, "invalid_calibration", pointer, lexical)
    valid <- if (key == "kind") {
      .oba_vp_string(value, lexical) &&
        .oba_vp_text_in(value, c(
          "educational-hand-fixture",
          "commissioned"
        ))
    } else {
      .oba_vp_nonblank(value, lexical)
    }
    if (!valid) .oba_vp_error("invalid_calibration", .oba_vp_pointer(pointer, key))
  }
  .oba_vp_extras(
    provenance, c("kind", "trainingInterval", "estimator"), "invalid_calibration",
    pointer, lexical
  )
  .oba_vp_extras(
    calibration, c(names(identities), fields, "provenance"), "invalid_calibration",
    path, lexical
  )
  numbers
}
