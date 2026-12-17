# Frozen source-invariant input transformations through actual installed exports.
args <- commandArgs(TRUE)
stopifnot(length(args) == 2L, !file.exists(args[2]))
root <- normalizePath(args[1])
output <- args[2]
dir.create(output, recursive = TRUE)
ns <- asNamespace("openbuildinganalytics")
lookup <- function(name) base::get(name, ns, inherits = FALSE)
lookup(".oba_assert_package")(root)
source(file.path(root, "packages/r/conformance/screening-compare.R"))
parse <- lookup(".oba_ac_json_parse")
get <- lookup(".oba_ac_get")
text <- lookup(".oba_ac_character")
write <- lookup(".oba_ac_json_write")
map <- lookup(".oba_ac_map")
array <- lookup(".oba_ac_array")
save <- function(value, name) jsonlite::write_json(
  value, file.path(output, name), auto_unbox = TRUE, null = "null",
  na = "null", digits = NA, pretty = TRUE
)
path <- file.path(root,
  "docs/evidence/source-screening-r-native-20261217/_generated/wire-transforms/controls.json"
)
controls <- array(get(parse(readBin(path, "raw", file.info(path)$size)), "records", TRUE), TRUE)
stopifnot(length(controls) == 54L)
completed <- list()
for (i in seq_along(controls)) {
  control <- controls[[i]]
  id <- text(get(control, "ruleId", TRUE))
  variant <- text(get(control, "variant", TRUE))
  request <- get(control, "request", TRUE)
  configuration <- map(list("params", "screeningBinding"), list(
    get(request, "params", TRUE), get(request, "screeningBinding", TRUE)
  ))
  if (lookup(".oba_ac_has")(control, "expectedError", TRUE)) {
    fields <- get(control, "expectedError", TRUE)
    expected <- list(error = list(
      code = text(get(fields, "code", TRUE)), path = text(get(fields, "path", TRUE))
    ))
  } else {
    expected_path <- file.path(root, text(get(control, "expectedPath", TRUE)))
    stopifnot(identical(digest::digest(file = expected_path, algo = "sha256"),
                       text(get(control, "expectedSha256", TRUE))))
    expected <- jsonlite::fromJSON(expected_path, simplifyVector = FALSE)
  }
  for (route_value in array(get(control, "routes", TRUE), TRUE)) {
    route <- text(route_value)
    public <- getExportedValue("openbuildinganalytics", if (route == "json") {
      "oba_run_screening_json"
    } else "oba_run_screening_csv_json")
    if (route == "csv") {
      csv_path <- file.path(root, text(get(control, "csv", TRUE)))
      stopifnot(identical(digest::digest(file = csv_path, algo = "sha256"),
                         text(get(control, "csvSha256", TRUE))))
    }
    actual <- tryCatch({
      value <- if (route == "json") {
        public(id, request = write(request))
      } else public(id, csv = readBin(csv_path, "raw", file.info(csv_path)$size),
                    configuration = write(configuration))
      list(rawJson = value, value = jsonlite::fromJSON(value, simplifyVector = FALSE))
    }, error = function(e) list(unexpectedCondition = list(
      classes = class(e), message = conditionMessage(e)
    )))
    filename <- sprintf("%03d-%s.json", i - 1L, route)
    save(actual, filename)
    differences <- if (!is.null(actual$unexpectedCondition)) {
      "unexpected R condition"
    } else screening_differences(actual$value, expected)
    completed[[length(completed) + 1L]] <- list(
      ruleId = id, variant = variant, route = route, observed = filename,
      pass = !length(differences), differences = I(differences)
    )
    save(list(completed = completed), "progress.json")
    if (length(differences)) stop("FIRST transform discrepancy: ", id, "/", variant, "/", route)
  }
}
stopifnot(length(completed) == 90L)
lookup(".oba_assert_package")(root)
save(list(cases = 54L, routeCalls = 90L, allPassed = TRUE, completed = completed), "complete.json")
cat("54 frozen source-invariant transforms /90 installed public calls PASS\n")
