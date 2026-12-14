args <- commandArgs(TRUE)

root <- if (length(args)) args[1] else "/oba"

installed_mode <- "--installed" %in% args

if (installed_mode) {
  namespace <- asNamespace("openbuildinganalytics")
  (
    base::get(
      ".oba_source_assert_cli",
      namespace,
      inherits = FALSE
    )
  )(root, "packages/r/conformance/openfdd-primitives.R")
} else {
  namespace <- new.env(parent = globalenv())
  for (
    path in list.files(
      file.path(root, "packages/r/R"),
      pattern = "^openfdd_profile.*[.]R$",
      full.names = TRUE
    )
  ) {
    sys.source(path, namespace)
  }
}

controls <- jsonlite::fromJSON(
  file.path(root, "packages/r/inst/openfdd-profile/primitive-controls.json"),
  simplifyVector = FALSE
)

hex <- function(value) {
  paste(
    sprintf(
      "%02x",
      as.integer(
        writeBin(
          value,
          raw(),
          size = 8,
          endian = "big"
        )
      )
    ),
    collapse = ""
  )
}

results <- list()

for (i in seq_along(controls$requests)) {
  request <- controls$requests[[i]]
  expected <- controls$expectedPgResults[[i]]
  op <- request$op
  if (op == "rss") {
    actual <- hex(namespace$.oba_source_rss(request$a, request$b, request$fan))
  } else if (op == "ratio") {
    if (request$b != "1000000") {
      stop("control not a source-microsecond projection")
    }
    actual <- hex(namespace$.oba_source_seconds(namespace$.oba_source_big(request$a)))
  } else {
    a <- namespace$.oba_source_num_parse(request$a)
    actual <- if (op == "parse") {
      a
    } else if (op == "sqrt") {
      namespace$.oba_source_num_sqrt(a)
    } else {
      b <- namespace$.oba_source_num_parse(request$b)
      switch(op,
        add = namespace$.oba_source_num_add(a, b),
        sub = namespace$.oba_source_num_sub(
          a,
          b
        ),
        mul = namespace$.oba_source_num_mul(a, b),
        div = namespace$.oba_source_num_div(
          a,
          b
        )
      )
    }
    actual <- namespace$.oba_source_num_text(actual)
  }
  results[[i]] <- list(
    index = i,
    pass = identical(actual, expected),
    actual = actual,
    expected = expected
  )
  if (!identical(actual, expected)) {
    message(i, " ", op, ": ", actual, " != ", expected)
  }
}

passed <- sum(vapply(results, `[[`, FALSE, "pass"))

cat("Native R PG primitive controls: ", passed, "/", length(results), "\n", sep = "")

jsonlite::write_json(
  list(passed = passed, total = length(results), results = results),
  file.path(root, "source-primitives.json"),
  auto_unbox = TRUE,
  null = "null"
)

if (installed_mode) {
  (base::get(".oba_source_assert_cli", namespace, inherits = FALSE))(
    root,
    "packages/r/conformance/openfdd-primitives.R"
  )
}

if (passed != length(results)) quit(status = 1)
