.oba_ac_arithmetic <- function() {
  stop(structure(list(message = "arithmetic_unavailable", call = NULL),
    class = c("oba_aircx_arithmetic", "error", "condition")
  ))
}

.oba_ac_checked <- function(value) {
  if (!is.finite(value)) .oba_ac_arithmetic()
  value
}

.oba_ac_sum <- function(values) {
  total <- 0
  for (value in values) total <- .oba_ac_checked(total + value)
  total
}

.oba_ac_mean <- function(values) .oba_ac_checked(.oba_ac_sum(values) / length(values))

.oba_ac_forward <- function(value, unit, group = NULL) {
  if (unit %in% c("\u00b0C", "\u00b0F")) {
    scaled <- .oba_ac_checked(value * 1.8)
    return(.oba_ac_checked(scaled + 32))
  }
  if (unit %in% c("K", "\u00b0F difference")) {
    return(.oba_ac_checked(value * 1.8))
  }
  if (unit == "inH2O" || (unit == "Pa" && group != "hot-water")) {
    return(.oba_ac_checked(value / 249.08891))
  }
  if (unit == "psi" || (unit == "Pa" && group == "hot-water")) {
    return(.oba_ac_checked(value / 6894.757293168))
  }
  .oba_ac_checked(value)
}

.oba_ac_inverse <- function(value, unit) {
  if (unit == "\u00b0F") {
    difference <- value - 32
    return(difference / 1.8)
  }
  if (unit == "\u00b0F difference") {
    return(value / 1.8)
  }
  if (unit == "inH2O") {
    return(value * 249.08891)
  }
  if (unit == "psi") {
    return(value * 6894.757293168)
  }
  value
}

.oba_ac_sorted <- function(values) {
  # Stable bottom-up merge sort: numeric ties retain chronological order and bits.
  count <- length(values)
  width <- 1
  while (width < count) {
    result <- values
    for (start in seq.int(1, count, by = width * 2)) {
      middle <- min(start + width, count + 1)
      end <- min(start + width * 2, count + 1)
      left <- start
      right <- middle
      for (destination in seq.int(start, end - 1)) {
        if (left < middle && (right >= end || values[left] <= values[right])) {
          result[destination] <- values[left]
          left <- left + 1
        } else {
          result[destination] <- values[right]
          right <- right + 1
        }
      }
    }
    values <- result
    width <- width * 2
  }
  values
}

.oba_ac_extreme <- function(values, maximum) {
  if (!length(values)) .oba_ac_arithmetic()
  result <- values[1L]
  if (length(values) > 1L) {
    for (value in values[-1L]) {
      if ((maximum && value > result) || (!maximum && value < result)) result <- value
    }
  }
  result
}
