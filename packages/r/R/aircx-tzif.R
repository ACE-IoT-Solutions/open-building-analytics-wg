.oba_ac_tzif_u32 <- function(bytes, at) {
  value <- 0
  for (i in seq.int(at, at + 3L)) value <- value * 256 + bytes[i]
  value
}

.oba_ac_tzif_i64 <- function(bytes, at) {
  value <- .oba_ac_i()
  for (i in seq.int(at, at + 7L)) {
    value <- .oba_ac_i_add(
      .oba_ac_i_mul(value, 256),
      .oba_ac_i(bytes[i])
    )
  }
  if (bytes[at] >= 128L) value <- .oba_ac_i_sub(value, .oba_ac_i_shift(.oba_ac_i(1), 64))
  value
}

.oba_ac_tzif_header <- function(bytes, at) {
  if (at + 43L > length(bytes) || !identical(bytes[seq.int(at, at + 3L)], utf8ToInt("TZif"))) {
    stop("Invalid owned AIRCx TZif header")
  }
  counts <- vapply(0:5, function(i) .oba_ac_tzif_u32(bytes, at + 20L + i * 4L), 0)
  names(counts) <- c("ut", "standard", "leaps", "times", "types", "characters")
  counts
}

.oba_ac_tzif_size <- function(counts, width) {
  counts[["times"]] * (width + 1) + counts[["types"]] * 6 + counts[["characters"]] +
    counts[["leaps"]] * (width + 4) + counts[["standard"]] + counts[["ut"]]
}

.oba_ac_tzif <- function(raw) {
  bytes <- as.integer(raw)
  first <- .oba_ac_tzif_header(bytes, 1L)
  if (!bytes[5L] %in% c(50L, 51L, 52L)) stop("Unsupported owned AIRCx TZif version")
  second_at <- 45 + .oba_ac_tzif_size(first, 4)
  counts <- .oba_ac_tzif_header(bytes, second_at)
  at <- second_at + 44
  end <- at + .oba_ac_tzif_size(counts, 8)
  if (counts[["leaps"]] != 0 || counts[["types"]] < 1 || counts[["types"]] > 256 ||
        end + 1 > length(bytes)) {
    stop("Invalid owned POSIX AIRCx clock resource")
  }
  transitions <- vector("list", counts[["times"]])
  for (i in seq_along(transitions)) {
    transitions[[i]] <- .oba_ac_tzif_i64(bytes, at)
    at <- at + 8
    if (i > 1L && .oba_ac_i_cmp(transitions[[i - 1L]], transitions[[i]]) >= 0) {
      stop("Unordered owned AIRCx TZif transitions")
    }
  }
  indices <- if (length(transitions)) {
    bytes[seq.int(at, at + length(transitions) - 1)] +
      1L
  } else {
    integer()
  }
  at <- at + length(transitions)
  if (any(indices > counts[["types"]])) stop("Invalid owned AIRCx TZif type index")
  offsets <- numeric(counts[["types"]])
  for (i in seq_along(offsets)) {
    offset <- .oba_ac_tzif_u32(bytes, at)
    if (offset >= 2147483648) offset <- offset - 4294967296
    offsets[i] <- offset
    at <- at + 6
  }
  if (bytes[end] != 10L || tail(bytes, 1L) != 10L) stop("Invalid owned AIRCx TZif footer framing")
  footer <- if (end + 1 == length(bytes)) integer() else bytes[seq.int(end + 1, length(bytes) - 1)]
  if (any(footer < 32L | footer > 126L)) stop("Invalid owned AIRCx TZif footer text")
  rule <- if (length(footer)) .oba_ac_posix(intToUtf8(footer)) else NULL
  list(transitions = transitions, indices = indices, offsets = offsets, rule = rule)
}

.oba_ac_zone_offset <- function(zone, seconds) {
  count <- length(zone$transitions)
  tick <- .oba_ac_i(seconds)
  after_last <- !count || .oba_ac_i_cmp(tick, zone$transitions[[count]]) >= 0
  if (after_last && !is.null(zone$rule)) {
    return(.oba_ac_posix_offset(zone$rule, seconds))
  }
  if (!count || .oba_ac_i_cmp(tick, zone$transitions[[1L]]) < 0) {
    return(zone$offsets[1L])
  }
  low <- 1
  high <- count + 1
  while (low < high) {
    middle <- floor((low + high) / 2)
    if (.oba_ac_i_cmp(zone$transitions[[middle]], tick) <= 0) low <- middle + 1 else high <- middle
  }
  zone$offsets[zone$indices[low - 1]]
}
