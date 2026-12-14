.oba_source_op <- function(a, b, operator) {
  value <- switch(
    operator,
    `+` = a + b,
    `-` = a - b,
    `*` = a * b,
    `/` = {
      if (b == 0) .oba_source_error("division_by_zero", "Source float8 division by zero")
      a / b
    }

  )
  if (!is.finite(value)) {
    .oba_source_error("float_overflow", "Source float8 arithmetic overflow")
  }
  if (value == 0 && operator == "*" && a != 0 && b != 0) {
    .oba_source_error("float_underflow", "Source float8 product underflow")
  }
  if (value == 0 && operator == "/" && a != 0) {
    .oba_source_error("float_underflow", "Source float8 quotient underflow")
  }
  value
}

.oba_source_present <- function(row, names) {
  values <- unlist(row[names])
  if (length(values) != length(names) || anyNA(values)) {
    return(NULL)
  }
  values
}

.oba_source_zero <- function(row, name, capture = NULL) {
  value <- row[[name]]
  fallback <- is.null(value) || is.na(value)
  result <- if (fallback) {
    0
  } else {
    value
  }
  if (!is.null(capture)) {
    state <- capture$state
    if (name %in% names(state$effective)) {
      state$effective[[name]][capture$index] <- result
      state$provenance[[name]][capture$index] <- if (fallback) {
        "source_fallback"
      } else {
        "admitted"
      }
    }
  }
  result
}

.oba_source_predicate <- function(id, row, p, capture = NULL) {
  w <- p$wire
  s <- "discharge_air_temperature"
  sp <- "discharge_air_temperature_setpoint"
  m <- "mixed_air_temperature"
  r <- "return_air_temperature"
  o <- "outdoor_air_intake_temperature"
  h <- "heating_valve_position_command"
  c <- "cooling_valve_position_command"
  d <- "outdoor_air_intake_damper_position_command"
  if (id == "FC1") {
    x <- .oba_source_present(
      row,
      c(
        "discharge_air_static_pressure",
        "discharge_air_static_pressure_setpoint",
        "supply_fan_speed_command"

      )
    )
    return(
      !is.null(x) && x[1] < .oba_source_op(x[2], w[["eps_dsp"]], "-") && x[3] >=
        p$threshold
    )
  }
  if (id %in% c("FC2", "FC3")) {
    x <- .oba_source_present(row, c(m, r, o))
    if (is.null(x)) {
      return(FALSE)
    }
    if (id == "FC2") {
      return(
        .oba_source_op(x[1], w[["eps_mat"]], "+") < min(
          .oba_source_op(
            x[2],
            w[["eps_rat"]],
            "-"

          ),
          .oba_source_op(x[3], w[["eps_oat"]], "-")
        )
      )
    }
    return(
      .oba_source_op(x[1], w[["eps_mat"]], "-") > max(
        .oba_source_op(
          x[2],
          w[["eps_rat"]],
          "+"

        ),
        .oba_source_op(x[3], w[["eps_oat"]], "+")
      )
    )
  }
  if (id == "FC5") {
    x <- .oba_source_present(row, c(s, m, h))
    return(
      !is.null(x) && x[3] > w[["htg_on_min"]] && .oba_source_op(
        x[1],
        w[["eps_sat"]],
        "+"

      ) <= .oba_source_op(
        .oba_source_op(x[2], w[["eps_mat"]], "-"),
        w[["delta_supply_fan"]],
        "+"

      )
    )
  }
  if (id == "FC6") {
    x <- .oba_source_present(
      row,
      c(
        m,
        r,
        o,
        "supply_fan_command",
        "terminal_unit_discharge_air_total_volume_flow_rate"
      )
    )
    if (
      is.null(
        x
      ) || x[5] <= 0 || abs(.oba_source_op(x[2], x[3], "-")) < w[["oat_rat_delta_min"]]
    ) {
      return(FALSE)
    }
    numerator <- .oba_source_op(x[1], x[2], "-")
    denominator <- .oba_source_op(x[3], x[2], "-")
    target <- .oba_source_op(w[["min_flow_design"]], x[5], "/")
    if (denominator == 0) {
      return(FALSE)
    }
    actual <- .oba_source_op(numerator, denominator, "/")
    return(
      .oba_source_op(abs(.oba_source_op(actual, target, "-")), 100, "*") > w[["eps_airflow"]]
    )
  }
  if (id == "FC7") {
    x <- .oba_source_present(row, c(s, sp))
    return(
      !is.null(x) && x[1] < .oba_source_op(x[2], w[["eps_sat"]], "-") && .oba_source_zero(
        row,
        h,
        capture

      ) >= w[["htg_full_min"]]
    )
  }
  economical <- function() {
    .oba_source_zero(row, d, capture) > w[["econ_min_pos"]] && .oba_source_zero(
      row,
      c,
      capture

    ) < w[["clg_inactive_max"]]
  }
  full_cooling <- function() {
    .oba_source_zero(row, c, capture) > w[["clg_on_min"]] && .oba_source_zero(
      row,
      d,
      capture

    ) > w[["econ_full_open"]]
  }
  if (id == "FC8") {
    x <- .oba_source_present(row, c(s, m))
    return(
      !is.null(x) && economical() && abs(
        .oba_source_op(
          .oba_source_op(
            x[1],
            w[["delta_supply_fan"]],
            "-"

          ),
          x[2],
          "-"
        )
      ) > p$threshold
    )
  }
  if (id %in% c("FC9", "FC11")) {
    x <- .oba_source_present(row, c(o, sp))
    if (
      is.null(x) || !(
        if (id == "FC9") {
          economical()
        } else {
          full_cooling()
        }
      )
    ) {
      return(FALSE)
    }
    if (id == "FC9") {
      return(
        .oba_source_op(x[1], w[["eps_oat"]], "-") > .oba_source_op(
          .oba_source_op(
            x[2],
            w[["delta_supply_fan"]],
            "-"

          ),
          w[["eps_sat"]],
          "+"
        )
      )
    }
    return(
      .oba_source_op(x[1], w[["eps_oat"]], "+") < .oba_source_op(
        .oba_source_op(
          x[2],
          w[["delta_supply_fan"]],
          "-"

        ),
        w[["eps_sat"]],
        "-"
      )
    )
  }
  if (id == "FC10") {
    x <- .oba_source_present(row, c(m, o))
    return(
      !is.null(x) && full_cooling() && abs(.oba_source_op(x[1], x[2], "-")) >
        p$threshold
    )
  }
  outer <- function() {
    damper <- .oba_source_zero(row, d, capture)
    damper <= w[["econ_min_pos"]] || damper > w[["econ_full_open"]]
  }
  if (id == "FC12") {
    x <- .oba_source_present(row, c(s, m))
    return(
      !is.null(x) && .oba_source_zero(row, c, capture) > w[["clg_on_min"]] &&
        .oba_source_op(
          .oba_source_op(x[1], w[["eps_sat"]], "-"),
          w[["delta_supply_fan"]],
          "-"

        ) > .oba_source_op(x[2], w[["eps_mat"]], "+") && outer()
    )
  }
  if (id == "FC13-SAT-HIGH") {
    x <- .oba_source_present(row, c(s, sp))
    return(
      !is.null(x) && .oba_source_zero(row, c, capture) >= w[["clg_full_min"]] &&
        x[1] > .oba_source_op(x[2], w[["eps_sat"]], "+") && outer()
    )
  }
  if (id == "FC14") {
    x <- .oba_source_present(
      row,
      c("cooling_coil_inlet_air_temperature", "cooling_coil_outlet_air_temperature")
    )
    return(
      !is.null(x) && .oba_source_zero(row, c, capture) < w[["clg_inactive_max"]] &&
        (
          .oba_source_zero(row, d, capture) > w[["econ_min_pos"]] || .oba_source_zero(
            row,
            h,
            capture

          ) > w[["htg_on_min"]]
        ) && .oba_source_op(x[1], x[2], "-") >=
        p$threshold
    )
  }
  if (id == "FC15") {
    x <- .oba_source_present(
      row,
      c(
        "heating_coil_inlet_air_temperature",
        "heating_coil_outlet_air_temperature",
        h

      )
    )
    if (is.null(x) || x[3] > w[["htg_on_min"]]) {
      return(FALSE)
    }
    damper <- .oba_source_zero(row, d, capture)
    cooling <- .oba_source_zero(row, c, capture)
    region <- (damper > w[["econ_min_pos"]] && cooling < w[["clg_inactive_max"]]) ||
      (cooling > w[["clg_on_min"]] && damper <= w[["econ_min_pos"]]) || (
      cooling >
        w[["clg_on_min"]] && damper > w[["econ_full_open"]]
    )
    return(region && .oba_source_op(x[2], x[1], "-") >= p$threshold)
  }
  .oba_source_error("unsupported_profile", "No handwritten predicate for rule")
}
