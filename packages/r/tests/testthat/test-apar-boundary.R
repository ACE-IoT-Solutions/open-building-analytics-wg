test_that("APAR typed cells and binary64 clock boundary do not coerce kinds", {
  number <- openbuildinganalytics:::.oba_apar_number
  expect_identical(number(TRUE), NA_real_)
  expect_identical(number("1"), NA_real_)
  expect_identical(number(list(1)), NA_real_)
  expect_identical(number(1), 1.0)
  expect_identical(number(Inf), NA_real_)
  expect_identical(number(as.POSIXct(0, origin = "1970-01-01", tz = "UTC")), NA_real_)
})

test_that("dedicated APAR unknown selectors refuse before forcing payload promises", {
  for (selector in list("apar.r00", "apar.r29", "g36.mzvav.fc01", TRUE, list("apar.r01"), NULL)) {
    forced <- character()
    payload <- function(name) {
      forced <<- c(forced, name)
      stop(paste("payload forced", name))
    }
    error <- tryCatch(
      openbuildinganalytics:::oba_run_apar(
        selector,
        payload("inputs"), payload("binding"), payload("params"), payload("streaming")
      ),
      oba_apar_error = identity
    )
    expect_s3_class(error, "oba_apar_error")
    expect_s3_class(error, "oba_not_implemented")
    expect_identical(error$code, "not_implemented")
    expect_identical(error$path, "/ruleId")
    expect_identical(forced, character())
  }
})

test_that("APAR frame transport reads data.table columns without joins or mutation", {
  data <- data.table::data.table(timestamp_utc = c(0, 60), occupied = c(1, 1))
  data$cells <- list(1, TRUE)
  before <- data.table::copy(data)
  input <- openbuildinganalytics:::.oba_apar_frame_inputs(data)
  expect_identical(input$timestamps, c(0, 60))
  expect_identical(input$columns$cells, list(1, TRUE))
  expect_identical(data, before)
})

test_that("fixed APAR card availability fails closed without a catalog rescan", {
  available <- openbuildinganalytics:::.oba_apar_card_available
  path <- tempfile(fileext = ".json")
  expect_false(available(path, "apar.r01", 1L))
  card <- list(
    id = "apar.r01", pipeline = list(apar = list(
      policyId = "oba-apar-table-v1", ruleNumber = 1
    )),
    implementations = list(r = list(status = "implemented"))
  )
  write <- function(value) jsonlite::write_json(value, path, auto_unbox = TRUE)
  write(card)
  expect_true(available(path, "apar.r01", 1L))
  expect_false(available(path, "apar.r02", 2L))
  card$pipeline$apar$policyId <- "another-policy"
  write(card)
  expect_false(available(path, "apar.r01", 1L))
  card$pipeline$apar$policyId <- "oba-apar-table-v1"
  card$implementations$r$status <- "not_implemented"
  write(card)
  expect_false(available(path, "apar.r01", 1L))
  writeLines("[broken", path)
  expect_false(available(path, "apar.r01", 1L))
  unlink(path)
})

test_that("quoted empty CSV rows survive while genuinely blank physical lines skip", {
  records <- openbuildinganalytics:::.oba_apar_csv_records
  header <- "timestamp_utc,equipment_id,occupied,h\n"
  quoted <- records(paste0(header, '""\n'))
  expect_length(quoted, 2L)
  expect_identical(quoted[[2]], "")
  blank <- records(paste0(header, "\n2026-01-01T00:00:00Z,AHU-A,1,50\n"))
  expect_length(blank, 2L)
  fields <- records(paste0(header, ",,,\n"))
  expect_length(fields, 2L)
  expect_identical(fields[[2]], rep("", 4L))
})

test_that("APAR writer retains arrays, logical kinds, null and negative zero", {
  json <- openbuildinganalytics:::.oba_apar_json
  expect_identical(json(list(
    raw = list(TRUE, NA, FALSE), scalar = -0.0,
    empty = list(), reason = NULL
  )), '{"raw":[true,null,false],"scalar":-0.0,"empty":[],"reason":null}')
  expect_error(json(Inf), "unrepresentable")
  expect_error(json(NaN), "unrepresentable")
})

test_that("APAR file writer refuses a prior result before forcing a new body", {
  path <- tempfile(fileext = ".json")
  prior <- charToRaw("prior-output\n")
  writeBin(prior, path)
  error <- tryCatch(openbuildinganalytics:::.oba_apar_write_json(stop("body forced"), path),
    oba_apar_error = identity
  )
  expect_s3_class(error, "oba_apar_error")
  expect_identical(error$code, "output_exists")
  expect_identical(readBin(path, "raw", n = file.info(path)$size), prior)
  unlink(path)
})

test_that("APAR raw JSON reader distinguishes empty containers and preserves -0", {
  parse <- openbuildinganalytics:::.oba_apar_parse_json
  object <- parse("{}")
  array <- parse("[]")
  expect_identical(attr(object, "oba_json_kind"), "object")
  expect_identical(attr(array, "oba_json_kind"), "array")
  validate <- openbuildinganalytics:::.oba_apar_object
  expect_invisible(validate(object, character(), character(), "/parameters"))
  expect_error(validate(array, character(), character(), "/parameters"), class = "oba_apar_error")
  expect_identical(
    writeBin(parse("-0"), raw(), size = 8L, endian = "big"),
    as.raw(c(128, rep(0, 7)))
  )
  expect_identical(parse("true"), TRUE)
  expect_identical(parse('"1"'), "1")
  expect_null(parse("null"))
  expect_error(parse('{"x":1,"x":2}'), class = "oba_apar_error")
  expect_error(parse("{}[]"), class = "oba_apar_error")
})

test_that("APAR original clock projection refuses invented minute links", {
  clock <- openbuildinganalytics:::.oba_apar_clock_transport
  expect_error(clock(c("2026-01-01T00:00:00Z", "2026-01-01T00:01:00.0000001Z")),
    class = "oba_apar_error"
  )
  expect_identical(
    clock(c("2026-01-01T00:00:00.000001Z", "2026-01-01T00:01:00.000001Z")),
    c(1767225600.000001, 1767225660.000001)
  )
  expect_identical(clock(c("1969-12-31T23:59:59.75Z", "1970-01-01T00:00:59.75Z")), c(-.25, 59.75))
  expect_error(clock(as.POSIXct(c(0, 60), origin = "1970-01-01", tz = "UTC")),
    class = "oba_apar_error"
  )
  expect_error(clock(list(1767225600, "2026-01-01T00:01:00.0000001Z")),
    class = "oba_apar_error"
  )
})


test_that("empty objects retain object-kind and sorted missing-key semantics", {
  parse <- openbuildinganalytics:::.oba_apar_parse_json
  validate <- openbuildinganalytics:::.oba_apar_object
  error <- function(code, path, expression) {
    result <- tryCatch(force(expression), oba_apar_error = identity)
    expect_s3_class(result, "oba_apar_error")
    expect_identical(result$code, code)
    expect_identical(result$path, path)
  }
  expect_invisible(validate(list(), "heatingColumn", character(), "/commands"))
  expect_invisible(validate(parse("{}"), "heatingColumn", character(), "/commands"))
  error(
    "invalid_configuration", "/commands",
    validate(parse("[]"), "heatingColumn", character(), "/commands")
  )
  error(
    "invalid_configuration", "/commands/heatingColumn",
    validate(parse("{}"), "heatingColumn", "heatingColumn", "/commands")
  )
  binding <- list(
    occupancyColumn = "z", mode = list(kind = "supplied", column = "a"),
    commands = list()
  )
  description <- list(roles = character(), symbols = character(), changeover = FALSE)
  shape <- openbuildinganalytics:::.oba_apar_input_shape
  error(
    "missing_column", "/columns/a",
    shape(list(timestamps = list(), columns = parse("{}")), binding, description)
  )
  error(
    "invalid_input", "/columns",
    shape(list(timestamps = list(), columns = parse("[]")), binding, description)
  )
})


test_that("fractional eligibility is independent of predicate and gate readiness", {
  eligibility <- openbuildinganalytics:::.oba_apar_input_eligibility
  for (number in c(2L, 18L)) {
    parameters <- list(minimumTemperatureDifference = 6)
    expect_identical(
      eligibility(number, c(R = NA_real_, O = NA_real_), parameters),
      list(eligible = NA, arithmetic = FALSE)
    )
    expect_identical(
      eligibility(number, c(R = 20, O = 0), parameters),
      list(eligible = TRUE, arithmetic = FALSE)
    )
    expect_identical(
      eligibility(number, c(R = 5, O = 0), parameters),
      list(eligible = FALSE, arithmetic = FALSE)
    )
    expect_identical(
      eligibility(number, c(R = 20, O = NA_real_), parameters),
      list(eligible = NA, arithmetic = FALSE)
    )
    expect_identical(eligibility(
      number, c(R = 0, O = 0),
      list(minimumTemperatureDifference = 0)
    ), list(eligible = FALSE, arithmetic = FALSE))
    expect_identical(eligibility(
      number, c(R = .Machine$double.xmax, O = -.Machine$double.xmax),
      parameters
    ), list(eligible = NA, arithmetic = TRUE))
  }
  for (number in setdiff(1:28, c(2L, 18L))) {
    expect_identical(
      eligibility(number, numeric(), list()),
      list(eligible = TRUE, arithmetic = FALSE)
    )
  }
})
