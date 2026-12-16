cat("DOCUMENTATION ONLY: namespace/rd roclets with noncompiling load_source\n")
dput(R.version)
cat("roxygen2:", as.character(utils::packageVersion("roxygen2")), "\n")
cat("Command:", paste(commandArgs(FALSE), collapse = " "), "\n")
roxygen2::roxygenise("/work/packages/r", roclets = c("namespace", "rd"),
  load_code = roxygen2::load_source)
cat("ROXYGEN DOCUMENTATION COMPLETE\n")
