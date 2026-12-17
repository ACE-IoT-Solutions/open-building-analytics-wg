paths <- c(list.files("packages/r/R", "^screening-.*[.]R$", full.names = TRUE), "packages/r/R/api.R", "packages/r/R/openfdd_profile_public.R")
stopifnot(length(paths) == 8L)
for (path in paths) styler::style_file(path)
issues <- 0L
for (path in paths) {
  parse(path)
  found <- lintr::lint(path)
  if (length(found)) { print(found); issues <- issues + length(found) }
}
stopifnot(issues == 0L)
roxygen2::roxygenise("packages/r")
cat("Public R source/style/lint/documentation PASS\n")
