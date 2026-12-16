.oba_apar_finite <- function(value) {
  if (length(value) != 1L || !is.finite(value)) {
    stop(structure(list(message = "unrepresentable APAR arithmetic", call = NULL),
      class = c("oba_apar_arithmetic", "error", "condition")
    ))
  }
  value
}

.oba_apar_add <- function(a, b) .oba_apar_finite(a + b)
.oba_apar_sub <- function(a, b) .oba_apar_finite(a - b)
.oba_apar_mul <- function(a, b) .oba_apar_finite(a * b)
.oba_apar_div <- function(a, b) .oba_apar_finite(a / b)

.oba_apar_predicate <- function(number, values, parameters, transitions = NA_real_) {
  get <- function(symbol) if (symbol %in% names(values)) values[[symbol]] else NA_real_
  supply <- get("S")
  mixed <- get("M")
  outdoor <- get("O")
  return_air <- get("R")
  supply_setpoint <- get("SP")
  h <- get("h")
  c <- get("c")
  d <- get("d")
  co <- get("co")
  et <- parameters$temperatureAllowance
  fs <- parameters$supplyFanRise
  fr <- parameters$returnFanRise
  eh <- parameters$heatingTolerance
  ec <- parameters$coolingTolerance
  ed <- parameters$damperTolerance
  add <- .oba_apar_add
  sub <- .oba_apar_sub
  result <- tryCatch(
    {
      if (number %in% c(2L, 18L)) {
        separation <- abs(sub(return_air, outdoor))
        denominator <- sub(outdoor, return_air)
        if (separation < parameters$minimumTemperatureDifference || denominator == 0) {
          return(list(raw = NA, eligible = FALSE, arithmetic = FALSE))
        }
        fraction <- .oba_apar_div(sub(mixed, return_air), denominator)
        return(list(raw = abs(sub(fraction, parameters$minimumOutdoorFraction)) >
                      parameters$fractionAllowance, eligible = TRUE, arithmetic = FALSE))
      }
      raw <- switch(as.character(number),
        "1" = supply < sub(add(mixed, fs), et),
        "3" = abs(sub(h, 1)) <= eh && sub(supply_setpoint, supply) >= et,
        "4" = abs(sub(h, 1)) <= eh,
        "5" = outdoor > add(sub(supply_setpoint, fs), et),
        "6" = supply > add(sub(return_air, fr), et),
        "7" = abs(sub(sub(supply, fs), mixed)) > et,
        "8" = outdoor < sub(sub(supply_setpoint, fs), et),
        "9" = outdoor > add(co, et),
        "10" = abs(sub(outdoor, mixed)) > et,
        "11" = supply > add(add(mixed, fs), et),
        "12" = supply > add(sub(return_air, fr), et),
        "13" = abs(sub(c, 1)) <= ec && sub(supply, supply_setpoint) >= et,
        "14" = abs(sub(c, 1)) <= ec,
        "15" = outdoor < sub(co, et),
        "16" = supply > add(add(mixed, fs), et),
        "17" = supply > add(sub(return_air, fr), et),
        "19" = abs(sub(c, 1)) <= ec && sub(supply, supply_setpoint) >= et,
        "20" = abs(sub(c, 1)) <= ec,
        "21" = c > ec && h > eh && ed < d && d < sub(1, ed),
        "22" = h > eh && c > ec,
        "23" = h > eh && d > ed,
        "24" = ed < d && d < sub(1, ed) && c > ec,
        "25" = abs(sub(supply, supply_setpoint)) > et,
        "26" = mixed < sub(min(return_air, outdoor), et),
        "27" = mixed > add(max(return_air, outdoor), et),
        "28" = transitions > parameters$maximumTransitionsPerHour,
        .oba_apar_error("not_implemented", "/ruleId", "unknown APAR comparison")
      )
      list(raw = raw, eligible = TRUE, arithmetic = FALSE)
    },
    oba_apar_arithmetic = function(error) list(raw = NA, eligible = FALSE, arithmetic = TRUE)
  )
  result
}
