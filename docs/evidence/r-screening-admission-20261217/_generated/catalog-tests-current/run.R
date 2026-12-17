args <- commandArgs(TRUE)
library(testthat)
env <- new.env(parent = asNamespace("openbuildinganalytics"))
testthat::test_file(args[1], env = env, reporter = "summary",
                    stop_on_failure = TRUE, stop_on_warning = TRUE)
