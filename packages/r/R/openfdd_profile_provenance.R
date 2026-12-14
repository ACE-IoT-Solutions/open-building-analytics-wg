.oba_source_assert_cli <- function(root, relative) {
  installed <- .oba_assert_package(root)
  files <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  if (length(files) != 1) {
    .oba_source_error("source_mismatch", "Executing Rscript required")
  }
  executing <- normalizePath(sub("^--file=", "", files), mustWork = TRUE)
  expected <- installed$files[[relative]]
  actual <- digest::digest(file = executing, algo = "sha256")
  if (is.null(expected) || !identical(actual, expected)) {
    .oba_source_error("source_mismatch", "Executing source helper differs from selected root")
  }
  .oba_source_registry()
  .oba_source_registry(root)
  invisible(installed)
}

.oba_source_corpus_fingerprint <- function(root) {
  paths <- sort(list.files(
    file.path(root, "rules/openfdd"),
    pattern = "^(case[.]json|input[.]csv|expected[.]json|card[.]yaml)$",
    full.names = TRUE,
    recursive = TRUE
  ))
  stats::setNames(vapply(
    paths,
    function(path) digest::digest(file = path, algo = "sha256"),
    ""
  ), substring(paths, nchar(root) + 2L))
}
