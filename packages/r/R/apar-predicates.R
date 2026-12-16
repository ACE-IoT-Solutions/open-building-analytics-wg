.oba_apar_finite <- function(value) {
  if (length(value) != 1L || !is.finite(value)) {
    stop(structure(list(message = "unrepresentable APAR arithmetic", call = NULL),
      class = c("oba_apar_arithmetic", "error", "condition")))
  }
  value
}

.oba_apar_add <- function(a, b) .oba_apar_finite(a + b)
.oba_apar_sub <- function(a, b) .oba_apar_finite(a - b)
.oba_apar_mul <- function(a, b) .oba_apar_finite(a * b)
.oba_apar_div <- function(a, b) .oba_apar_finite(a / b)

.oba_apar_predicate <- function(number, values, parameters, transitions = NA_real_) {
  get <- function(symbol) if (symbol %in% names(values)) values[[symbol]] else NA_real_
  S <- get("S")
  M <- get("M")
  O <- get("O")
  R <- get("R")
  SP <- get("SP")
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
  result <- tryCatch({
    if (number %in% c(2L, 18L)) {
      separation <- abs(sub(R, O))
      denominator <- sub(O, R)
      if (separation < parameters$minimumTemperatureDifference || denominator == 0) {
        return(list(raw = NA, eligible = FALSE, arithmetic = FALSE))
      }
      fraction <- .oba_apar_div(sub(M, R), denominator)
      return(list(raw = abs(sub(fraction, parameters$minimumOutdoorFraction)) >
        parameters$fractionAllowance, eligible = TRUE, arithmetic = FALSE))
    }
    raw <- switch(as.character(number),
      "1" = S < sub(add(M, fs), et),
      "3" = abs(sub(h, 1)) <= eh && sub(SP, S) >= et,
      "4" = abs(sub(h, 1)) <= eh,
      "5" = O > add(sub(SP, fs), et),
      "6" = S > add(sub(R, fr), et),
      "7" = abs(sub(sub(S, fs), M)) > et,
      "8" = O < sub(sub(SP, fs), et),
      "9" = O > add(co, et),
      "10" = abs(sub(O, M)) > et,
      "11" = S > add(add(M, fs), et),
      "12" = S > add(sub(R, fr), et),
      "13" = abs(sub(c, 1)) <= ec && sub(S, SP) >= et,
      "14" = abs(sub(c, 1)) <= ec,
      "15" = O < sub(co, et),
      "16" = S > add(add(M, fs), et),
      "17" = S > add(sub(R, fr), et),
      "19" = abs(sub(c, 1)) <= ec && sub(S, SP) >= et,
      "20" = abs(sub(c, 1)) <= ec,
      "21" = c > ec && h > eh && ed < d && d < sub(1, ed),
      "22" = h > eh && c > ec,
      "23" = h > eh && d > ed,
      "24" = ed < d && d < sub(1, ed) && c > ec,
      "25" = abs(sub(S, SP)) > et,
      "26" = M < sub(min(R, O), et),
      "27" = M > add(max(R, O), et),
      "28" = transitions > parameters$maximumTransitionsPerHour,
      .oba_apar_error("not_implemented", "/ruleId", "unknown APAR comparison")
    )
    list(raw = raw, eligible = TRUE, arithmetic = FALSE)
  }, oba_apar_arithmetic = function(error) list(raw = NA, eligible = FALSE, arithmetic = TRUE))
  result
}
