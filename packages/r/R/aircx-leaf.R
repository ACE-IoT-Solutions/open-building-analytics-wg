.oba_ac_leaf <- function(id, parameters, values, metric, test) {
  mean_of <- function(role) .oba_ac_mean(values(role))
  fraction <- function(role) .oba_ac_checked(.oba_ac_mean(values(role)) * 100)
  if (id == "aircx.air.low-sat") {
    return(test(metric("reheatFractionPercent", fraction("reheatFraction")) >
                  parameters$reheatFractionThreshold) &&
             test(metric("meanReheatCommand", mean_of("zoneReheat")) >
                    parameters$meanReheatThreshold))
  }
  if (id == "aircx.air.high-sat") {
    return(test(metric("highDamperFractionPercent", fraction("damperFraction")) >
                  parameters$highDamperFractionThreshold) &&
             test(metric("reheatFractionPercent", fraction("reheatFraction")) <
                    parameters$reheatFractionThreshold))
  }
  if (id %in% c("aircx.air.low-duct-pressure", "aircx.air.high-duct-pressure")) {
    ordered <- .oba_ac_sorted(values("zoneDampers"))
    count <- length(ordered)
    upper_count <- ceiling(count / 2)
    upper <- metric("upperHalfMeanDamper", .oba_ac_mean(tail(ordered, upper_count)))
    if (id == "aircx.air.high-duct-pressure") {
      return(test(upper <=
                    parameters$highPressureDamperThreshold))
    }
    return(test(upper > parameters$pressureUpperDamperThreshold) &&
             test(metric("lowerHalfMeanDamper", .oba_ac_mean(head(ordered, count - upper_count))) >
                    parameters$pressureLowerDamperThreshold))
  }
  if (id == "aircx.hw.high-loop-pressure") {
    return(test(metric("meanPumpCommand", mean_of("pumpCommands")) >
                  parameters$highPressurePumpThreshold) &&
             test(metric("meanOutdoorTemperature", mean_of("outdoorTemperature")) >
                    parameters$highPressureOutdoorThreshold))
  }
  if (id == "aircx.hw.high-supply-water-temperature") {
    return(test(metric("meanPumpCommand", mean_of("pumpCommands")) <
                  parameters$highSupplyPumpThreshold) &&
             test(metric("meanSupplyWaterTemperature", mean_of("supplyWaterTemperature")) >
                    parameters$highSupplyWaterThreshold))
  }
  if (id == "aircx.hw.low-water-delta-t") {
    supply <- values("supplyWaterTemperature")
    returning <- values("returnWaterTemperature")
    paired <- vapply(seq_along(supply), function(i) .oba_ac_checked(supply[i] - returning[i]), 0)
    delta <- metric("meanPairedWaterDelta", .oba_ac_mean(paired))
    deficit <- metric("deltaDeficit", .oba_ac_checked(parameters$desiredWaterDifference - delta))
    return(test(deficit > parameters$waterDifferenceDeficitAllowance))
  }
  .oba_ac_economizer_leaf(id, parameters, values, metric, test)
}

.oba_ac_economizer_leaf <- function(id, parameters, values, metric, test) {
  mean_damper <- function() .oba_ac_mean(values("outdoorDamperCommand"))
  thermal <- function() {
    mixed <- values("mixedTemperature")
    outdoor <- values("outdoorTemperature")
    returning <- values("returnTemperature")
    ratios <- vapply(seq_along(mixed), function(i) {
      numerator <- .oba_ac_checked(mixed[i] - returning[i])
      denominator <- .oba_ac_checked(outdoor[i] - returning[i])
      .oba_ac_checked(numerator / denominator)
    }, 0)
    .oba_ac_checked(.oba_ac_mean(ratios) * 100)
  }
  if (id == "aircx.econ.insufficient-economizing") {
    damper <- metric("meanDamper", mean_damper())
    return(test(damper < parameters$economizingDamperThreshold) ||
             (test(damper >= parameters$economizingDamperThreshold) &&
                test(metric("meanThermalOutdoorFraction", thermal()) <
                       parameters$economizingFractionThreshold)))
  }
  if (id == "aircx.econ.unnecessary-economizing") {
    return(test(metric("meanDamper", mean_damper()) > parameters$excessDamperThreshold))
  }
  if (id == "aircx.econ.excess-outdoor-intake") {
    fraction <- metric("meanThermalOutdoorFraction", thermal())
    if (!test(fraction > 0 && fraction < 125)) .oba_ac_unreliable()
    damper <- metric("meanDamper", mean_damper())
    damper_excess <- test(damper > parameters$excessDamperThreshold)
    excess <- metric(
      "fractionExcess",
      .oba_ac_checked(fraction - parameters$desiredOutdoorFraction)
    )
    fraction_excess <- test(excess > parameters$excessOutdoorFractionAllowance)
    return(damper_excess || fraction_excess)
  }
  if (id == "aircx.econ.insufficient-outdoor-intake") {
    fraction <- metric("meanThermalOutdoorFraction", thermal())
    if (!test(fraction > 0 && fraction < 125)) .oba_ac_unreliable()
    shortfall <- metric(
      "fractionShortfall",
      .oba_ac_checked(parameters$desiredOutdoorFraction - fraction)
    )
    return(test(shortfall > parameters$insufficientOutdoorFractionAllowance))
  }
  stop("Internal AIRCx leaf selection failure", call. = FALSE)
}

.oba_ac_unreliable <- function() {
  stop(structure(list(message = "unreliable_fraction", call = NULL),
    class = c("oba_aircx_unreliable", "error", "condition")
  ))
}
