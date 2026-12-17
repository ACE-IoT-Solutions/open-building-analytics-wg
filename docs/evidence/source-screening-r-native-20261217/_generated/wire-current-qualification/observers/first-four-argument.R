# Actual installed lexical exports against the immutable original183 authority.
args <- commandArgs(TRUE)
stopifnot(length(args) == 4L, !file.exists(args[2]))
root <- normalizePath(args[1])
output <- args[2]
route <- args[3]
carrier <- args[4]
stopifnot(route %in% c("json", "csv"), carrier %in% c("text", "raw", "class-json"))
stopifnot(route != "csv" || carrier != "class-json")
dir.create(output, recursive = TRUE)
ns <- asNamespace("openbuildinganalytics")
lookup <- function(name) base::get(name, ns, inherits = FALSE)
manifest <- lookup(".oba_assert_package")(root)
source(file.path(root, "packages/r/conformance/screening-compare.R"))
save <- function(value, name) jsonlite::write_json(
  value, file.path(output, name), auto_unbox = TRUE, null = "null", na = "null",
  digits = NA, pretty = TRUE
)
parse <- lookup(".oba_ac_json_parse")
get <- lookup(".oba_ac_get")
write <- lookup(".oba_ac_json_write")
map <- lookup(".oba_ac_map")
as_text <- lookup(".oba_ac_character")
wrap <- function(text) {
  if (carrier == "raw") return(charToRaw(text))
  if (carrier == "class-json") return(structure(text, class = "json"))
  text
}
index <- file.path(root, "docs/evidence/source-screening-native-admission/_generated/requests.jsonl")
requests <- lapply(readLines(index, warn = FALSE), parse)
stopifnot(length(requests) == 183L)
method <- if (route == "json") "oba_run_screening_json" else "oba_run_screening_csv_json"
public <- getExportedValue("openbuildinganalytics", method)
completed <- list()
for (i in seq_along(requests)) {
  request <- requests[[i]]
  id <- as_text(get(request, "ruleId", TRUE))
  case_id <- as_text(get(request, "caseId", TRUE))
  expected_path <- file.path(root, as_text(get(request, "expectedPath", TRUE)))
  expected_sha <- as_text(get(request, "expectedSha256", TRUE))
  stopifnot(identical(digest::digest(file = expected_path, algo = "sha256"), expected_sha))
  expected <- jsonlite::fromJSON(expected_path, simplifyVector = FALSE)
  configuration <- map(list("params", "screeningBinding"), list(
    get(request, "params", TRUE), get(request, "screeningBinding", TRUE)
  ))
  payload <- map(list("input", "params", "screeningBinding"), list(
    get(request, "input", TRUE), get(request, "params", TRUE),
    get(request, "screeningBinding", TRUE)
  ))
  csv_path <- file.path(dirname(expected_path), "input.csv")
  actual <- tryCatch({
    text <- if (route == "json") {
      public(id, request = wrap(write(payload)))
    } else {
      public(id, csv = if (carrier == "raw") {
        readBin(csv_path, "raw", file.info(csv_path)$size)
      } else rawToChar(readBin(csv_path, "raw", file.info(csv_path)$size)),
      configuration = wrap(write(configuration)))
    }
    list(rawJson = text, value = jsonlite::fromJSON(text, simplifyVector = FALSE))
  }, error = function(e) list(unexpectedCondition = list(
    classes = class(e), message = conditionMessage(e)
  )))
  filename <- sprintf("%03d.json", i - 1L)
  save(actual, filename)
  differences <- if (!is.null(actual$unexpectedCondition)) {
    "unexpected R condition"
  } else screening_differences(actual$value, expected)
  completed[[i]] <- list(ruleId = id, caseId = case_id, observed = filename,
                        pass = !length(differences), differences = I(differences),
                        expectedPath = substring(expected_path, nchar(root) + 2L),
                        expectedSha256 = expected_sha)
  save(list(route = route, carrier = carrier, completed = completed), "progress.json")
  if (length(differences)) stop("FIRST lexical discrepancy retained: ", id, "/", case_id)
}
lookup(".oba_assert_package")(root)
save(list(route = route, carrier = carrier, cases = length(completed),
          functions = length(manifest$functions), allPassed = TRUE,
          completed = completed), "complete.json")
cat(route, carrier, ": 183 actual installed lexical cases PASS\n")
