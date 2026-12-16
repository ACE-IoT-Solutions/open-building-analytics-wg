apar_control_ns_text <- function(value) {
  if (is.null(value)) return(NULL)
  negative <- substr(value, 1L, 1L) == "-"
  digits <- if (negative) substring(value, 2L) else value
  digits <- paste0(strrep("0", max(0L, 10L - nchar(digits))), digits)
  split <- nchar(digits) - 9L
  whole <- as.double(substr(digits, 1L, split))
  nanos <- as.double(substring(digits, split + 1L))
  if (negative) {
    if (nanos > 0) {
      whole <- -whole - 1
      nanos <- 1e9 - nanos
    } else whole <- -whole
  }
  # Test transport only: format exact integral seconds, then append the original
  # nine digits. POSIXct never receives or projects the fractional observation.
  text <- format(as.POSIXct(whole, origin = "1970-01-01", tz = "UTC"),
    "%Y-%m-%dT%H:%M:%S", tz = "UTC", usetz = FALSE)
  paste0(text, ".", sprintf("%09.0f", nanos), "Z")
}

apar_control_clocks <- function(root) {
  data <- apar_control_load(root, "apar-rust-candidate/clock-controls/controls.json")
  count <- 0L
  clock <- apar_control_lookup(".oba_apar_clock_transport")
  for (case in data$controls) {
    values <- lapply(case$utcNanoseconds, apar_control_ns_text)
    if (!case$expected$accepted) {
      apar_control_refusal(function() clock(values), case$expected$code, case$expected$path)
    } else {
      actual <- clock(values)
      apar_control_equal(diff(actual)[1] == 60, case$expected$admitted60SecondLink, case$id)
      if ("projectedSeconds" %in% names(case$expected)) {
        apar_control_equal(actual, case$expected$projectedSeconds, paste0(case$id, "/projection"))
      }
    }
    count <- count + 1L
  }
  controls <- apar_control_load(root,
    "apar-native-admission/python-clock-domain-overlay/controls/mixed-clock-hand-controls.json")
  for (case in controls) {
    times <- lapply(case$exactNanoseconds, apar_control_ns_text)
    if (case$id == "datetime-then-raw-f64") times[[2]] <- 1767225660 else times[[1]] <- 1767225600
    apar_control_refusal(function() clock(times), "invalid_timestamp", "/rows/1/timestamp")
    count <- count + 1L
  }
  count
}

apar_control_hex <- function(value) {
  pieces <- strsplit(sub("^0x", "", value), "p", fixed = TRUE)[[1]]
  fraction <- strsplit(pieces[1], ".", fixed = TRUE)[[1]]
  digits <- paste(fraction, collapse = "")
  significand <- 0
  for (digit in strsplit(tolower(digits), "", fixed = TRUE)[[1]]) {
    significand <- significand * 16 + match(digit, c(as.character(0:9), letters[1:6])) - 1
  }
  power <- as.integer(pieces[2]) - if (length(fraction) == 2L) 4L * nchar(fraction[2]) else 0L
  significand * 2^power
}

apar_control_boundaries <- function(root) {
  data <- apar_control_load(root, "apar-intake/boundary-addendum/operands.json")
  count <- 0L
  for (case in data$cases) {
    h <- apar_control_hex(case$commandHex)
    tolerance <- apar_control_hex(case$allowanceHex)
    actual <- apar_control_lookup(".oba_apar_predicate")(4L, c(h = h),
      list(heatingTolerance = tolerance))
    apar_control_equal(actual$raw, case$expectedFullCommand, case$id)
    count <- count + 1L
  }
  count
}
