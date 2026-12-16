cat("SYNTAX-ONLY: parse() without source()/eval() or candidate namespace loading\n")
dput(R.version)
cat("R_HOME:", R.home(), "\n")
cat("Rscript:", Sys.which("Rscript"), "\n")
cat("R_DEFAULT_PACKAGES:", Sys.getenv("R_DEFAULT_PACKAGES"), "\n")
cat("Command:", paste(commandArgs(FALSE), collapse = " "), "\n")
setwd("/work")
files <- sort(list.files("packages/r", pattern = "[.]R$", recursive = TRUE, full.names = TRUE),
  method = "radix")
for (path in files) {
  cat("PARSE", path, "\n")
  invisible(parse(file = path, keep.source = FALSE))
}
cat("PARSE PASS:", length(files), "files\n")
