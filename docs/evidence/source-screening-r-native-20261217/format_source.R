paths <- list.files("packages/r/R", pattern = "^screening-.*[.]R$", full.names = TRUE)
stopifnot(length(paths) == 5L)
for (path in paths) styler::style_file(path)
issues <- 0L
for (path in paths) {
  parse(path)
  found <- lintr::lint(path)
  if (length(found)) {
    print(found)
    issues <- issues + length(found)
  }
}
stopifnot(issues == 0L)
cat("Five handwritten native R modules: parse/style/lint PASS\n")
