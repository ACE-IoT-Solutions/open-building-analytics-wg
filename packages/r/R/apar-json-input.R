.oba_apar_parse_json <- function(text, path = "") {
  # Own token kinds before native conversion. Decode only delimited strings with jsonlite.
  characters <- strsplit(text, "", fixed = TRUE)[[1]]
  state <- new.env(parent = emptyenv())
  state$i <- 1L
  n <- length(characters)
  fail <- function() .oba_apar_config_error(path, "invalid APAR JSON transport")
  skip <- function() {
    while (state$i <= n && characters[state$i] %in% c(" ", "\t", "\r", "\n")) {
      state$i <- state$i + 1L
    }
  }
  string <- function() {
    start <- state$i
    state$i <- state$i + 1L
    while (state$i <= n) {
      character <- characters[state$i]
      if (character == '"') {
        state$i <- state$i + 1L
        token <- paste(characters[start:(state$i - 1L)], collapse = "")
        return(tryCatch(jsonlite::fromJSON(token, simplifyVector = FALSE),
          error = function(error) fail()
        ))
      }
      if (character == "\\") {
        state$i <- state$i + 1L
        if (state$i > n) fail()
      } else if (utf8ToInt(character) < 32L) {
        fail()
      }
      state$i <- state$i + 1L
    }
    fail()
  }
  value <- function() {
    skip()
    if (state$i > n) fail()
    character <- characters[state$i]
    if (character == '"') {
      return(string())
    }
    if (character %in% c("{", "[")) {
      object <- character == "{"
      close <- if (object) "}" else "]"
      result <- if (object) stats::setNames(list(), character()) else list()
      state$i <- state$i + 1L
      skip()
      if (state$i <= n && characters[state$i] == close) {
        state$i <- state$i + 1L
      } else {
        repeat {
          skip()
          if (object) {
            if (state$i > n || characters[state$i] != '"') fail()
            key <- string()
            if (key %in% names(result)) fail()
            skip()
            if (state$i > n || characters[state$i] != ":") fail()
            state$i <- state$i + 1L
            result[key] <- list(value())
          } else {
            result[length(result) + 1L] <- list(value())
          }
          skip()
          if (state$i > n) fail()
          delimiter <- characters[state$i]
          state$i <- state$i + 1L
          if (delimiter == close) break
          if (delimiter != ",") fail()
        }
      }
      attr(result, "oba_json_kind") <- if (object) "object" else "array"
      return(result)
    }
    start <- state$i
    while (state$i <= n && !characters[state$i] %in% c(",", "]", "}", " ", "\t", "\r", "\n")) {
      state$i <- state$i + 1L
    }
    if (state$i == start) fail()
    token <- paste(characters[start:(state$i - 1L)], collapse = "")
    if (token == "null") {
      return(NULL)
    }
    if (token == "true") {
      return(TRUE)
    }
    if (token == "false") {
      return(FALSE)
    }
    grammar <- "\\A-?(?:0|[1-9][0-9]*)(?:[.][0-9]+)?(?:[eE][+-]?[0-9]+)?\\z"
    if (!grepl(grammar, token, perl = TRUE)) fail()
    number <- as.double(token)
    if (number == 0 && substr(token, 1L, 1L) == "-") number <- -abs(number)
    number
  }
  result <- value()
  skip()
  if (state$i <= n) fail()
  result
}

.oba_apar_read_json <- function(path, location = "") {
  bytes <- readBin(path, "raw", n = file.info(path)$size)
  if (any(bytes == as.raw(0))) .oba_apar_config_error(location, "NUL is not a JSON byte")
  text <- rawToChar(bytes)
  if (is.na(iconv(text, from = "UTF-8", to = "UTF-8", sub = NA_character_))) {
    .oba_apar_config_error(location, "invalid UTF-8 JSON transport")
  }
  .oba_apar_parse_json(text, location)
}
