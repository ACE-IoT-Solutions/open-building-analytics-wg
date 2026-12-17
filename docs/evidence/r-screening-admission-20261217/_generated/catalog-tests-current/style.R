args <- commandArgs(TRUE)
styler::style_file(args[1])
lints <- lintr::lint(args[1], linters = lintr::linters_with_defaults(
  line_length_linter = lintr::line_length_linter(100L), object_usage_linter = NULL
))
print(lints)
stopifnot(!length(lints))
