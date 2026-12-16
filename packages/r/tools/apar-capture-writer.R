apar_capture_open <- function(out) {
  sidecar <- paste0(out, ".cases.jsonl")
  reservation <- paste0(out, ".capture")
  if (apar_capture_exists(out) || apar_capture_exists(sidecar) || apar_capture_exists(reservation)) {
    stop("refusing to replace an existing APAR capture or partial proof")
  }
  if (!dir.create(reservation, showWarnings = FALSE)) stop("cannot reserve exclusive capture directory")
  staging <- file.path(reservation, "new-sidecar")
  if (!file.create(staging, showWarnings = FALSE)) stop("cannot create reserved capture staging file")
  # link() refuses an existing destination. No truncate/copy/rename fallback.
  if (!file.link(staging, sidecar)) stop("cannot exclusively publish the APAR JSONL sidecar")
  unlink(staging)
  list(out = out, sidecar = sidecar, reservation = reservation,
    stream = file(sidecar, open = "ab"))
}

apar_capture_exists <- function(path) {
  if (file.exists(path)) return(TRUE)
  link <- Sys.readlink(path)
  !is.na(link) && nzchar(link)
}

apar_capture_append <- function(writer, record, serialize) {
  bytes <- charToRaw(paste0(serialize(record), "\n"))
  writeBin(bytes, writer$stream)
  flush(writer$stream)
  invisible(record)
}

apar_capture_finish <- function(writer, records, serialize) {
  staging <- file.path(writer$reservation, "complete-array.json")
  if (file.exists(staging)) stop("refusing to replace a staged completed capture")
  writeLines(serialize(records), staging, useBytes = TRUE)
  if (!file.link(staging, writer$out)) stop("cannot exclusively publish the completed APAR capture")
  unlink(staging)
  invisible(writer$out)
}
