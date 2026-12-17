# Compare the two independently implemented corpus collectors on seven new resources.
# This copies/mutates no installed package and never calls a detector.
args <- commandArgs(TRUE)
stopifnot(length(args) == 3L, !file.exists(args[3]))
root <- normalizePath(args[1])
controls <- jsonlite::fromJSON(args[2], simplifyVector = FALSE)
source(file.path(root, "packages/r/conformance/digest.R"))
dir.create(args[3], recursive = TRUE)
save <- function(value, name) jsonlite::write_json(
  value, file.path(args[3], name), auto_unbox = TRUE,
  null = "null", digits = NA, pretty = TRUE
)
baseline <- corpus_digest(root)
save(list(actual = baseline, expected = controls$baseline), "baseline.json")
stopifnot(identical(baseline, controls$baseline))
rows <- list()
for (control in controls$controls) {
  path <- file.path(root, control$path)
  original <- readBin(path, "raw", n = file.info(path)$size)
  stopifnot(identical(digest::digest(original, algo = "sha256", serialize = FALSE),
                      control$beforeSha256))
  tryCatch({
    changed <- c(original, as.raw(10L))
    writeBin(changed, path)
    actual <- corpus_digest(root)
    row <- list(path = control$path, actual = actual, expected = control$digest,
                modifiedSha256 = digest::digest(file = path, algo = "sha256"),
                pass = identical(actual, control$digest) && !identical(actual, baseline))
    rows[[length(rows) + 1L]] <- row
    save(list(completed = rows), "progress.json")
    stopifnot(row$pass, identical(row$modifiedSha256, control$afterSha256))
  }, finally = writeBin(original, path))
  stopifnot(identical(readBin(path, "raw", n = file.info(path)$size), original),
            identical(corpus_digest(root), baseline))
}
stopifnot(length(rows) == 7L)
save(list(controls = rows, allPassed = TRUE, originalsRestored = TRUE,
          baseline = baseline, scientificCalls = 0L), "complete.json")
cat("Seven R resource sensitivities and Python/R collector equality PASS\n")
