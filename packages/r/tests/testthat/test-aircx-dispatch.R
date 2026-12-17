ac_poison <- function(expression) {
  generics <- c("[[", "length", "Ops", "as.character", "[[", "[[", "$")
  classes <- c(rep("oba_aircx_string", 4L), "oba_aircx_map", "oba_aircx_number", "oba_aircx_error")
  hooks <- paste(generics, classes, sep = ".")
  table <- get(".__S3MethodsTable__.", envir = asNamespace("base"), inherits = FALSE)
  present <- vapply(hooks, exists, FALSE, envir = table, inherits = FALSE)
  original <- lapply(seq_along(hooks), function(i) {
    if (present[i]) {
      get(hooks[i],
        envir =
          table
      )
    } else {
      NULL
    }
  })
  on.exit(for (i in seq_along(hooks)) {
    if (present[i]) {
      assign(hooks[i], original[[i]], envir = table)
    } else {
      rm(
        list = hooks[i],
        envir = table
      )
    }
  }, add = TRUE)
  counter <- new.env(parent = emptyenv())
  counter$hits <- 0L
  poison <- function(...) {
    counter$hits <- counter$hits + 1L
    stop("AIRCx S3 poison reached")
  }
  for (i in seq_along(hooks)) {
    base::registerS3method(generics[i], classes[i], poison,
      envir = asNamespace("base")
    )
  }
  consumer <- new.env(parent = environment(.oba_ac_json_parse))
  consumer$string <- structure(c(65L, 0L), class = "oba_aircx_string")
  consumer$object <- structure(list(keys = list("a"), values = list(NULL)), class = "oba_aircx_map")
  consumer$number <- structure(list(token = "-0"), class = "oba_aircx_number")
  consumer$error <- structure(list(code = "invalid_shape", path = "/request"),
    class =
      "oba_aircx_error"
  )
  probes <- list(
    quote(string[[1L]]), quote(length(string)), quote(string == string),
    quote(as.character(string)),
    quote(object[[1L]]), quote(number[[1L]]), quote(error$code)
  )
  for (probe in probes) {
    counter$hits <- 0L
    actual <- tryCatch(eval(probe, envir = consumer), error = identity)
    if (!inherits(actual, "error") || conditionMessage(actual) !=
          "AIRCx S3 poison reached" || counter$hits != 1L) {
      stop("AIRCx positive S3 reachability control failed")
    }
    expect_identical(counter$hits, 1L)
  }
  counter$hits <- 0L
  force(expression)
  expect_identical(counter$hits, 0L)
}

test_that("AIRCx owned internals avoid dispatch and typed forged labels are refused", {
  ac_poison({
    string <- .oba_ac_json_parse('"A\\u0000"')
    expect_identical(.oba_ac_points(string, TRUE), c(65L, 0L))
    expect_false(.oba_ac_text(string, FALSE))
    expect_identical(.oba_ac_json_write(string), '"A\\u0000"')
    object <- .oba_ac_json_parse('{"A\\u0000":null}')
    expect_true(.oba_ac_has(object, string, TRUE))
    expect_null(.oba_ac_get(object, string, TRUE))
    expect_false(.oba_ac_object(object, FALSE))
    number <- .oba_ac_json_parse("-0")
    expect_true(is.na(.oba_ac_number(number, FALSE)))
    expect_identical(.oba_ac_hex(.oba_ac_number(number, TRUE)), "-0x0.0p+0")
    expect_identical(.oba_ac_envelope(structure(list(code = "invalid_shape", path = "/request"),
                       class = "oba_aircx_error"
                     )), list(error = list(code = "invalid_shape", path = "/request")))
    expect_false(.oba_ac_scalar(object, FALSE))
  })
})
