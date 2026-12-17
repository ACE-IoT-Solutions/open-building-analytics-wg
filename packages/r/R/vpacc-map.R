.oba_vp_wire_object <- function(value) inherits(value, "oba_vp_wire_object")

.oba_vp_map <- function(keys, values) {
  if (any(vapply(keys, .oba_vp_wire_string, FALSE))) {
    return(structure(list(keys = keys, values = values), class = "oba_vp_wire_object"))
  }
  names(values) <- vapply(keys, identity, "")
  structure(values, class = "oba_vp_json_object")
}

.oba_vp_key_list <- function(value, lexical = FALSE) {
  if (lexical && .oba_vp_wire_object(value)) {
    return(unclass(value)[["keys", exact = TRUE]])
  }
  as.list(.oba_vp_keys(value))
}

.oba_vp_key_index <- function(value, key, lexical = FALSE) {
  if (!(lexical && .oba_vp_wire_object(value))) {
    if (.oba_vp_wire_string(key)) {
      return(NA_integer_)
    }
    return(match(key, names(value)))
  }
  keys <- .oba_vp_key_list(value, lexical)
  for (i in seq_along(keys)) {
    if (.oba_vp_text_equal(keys[[i]], key)) {
      return(i)
    }
  }
  NA_integer_
}

.oba_vp_has <- function(value, key, lexical = FALSE) {
  index <- .oba_vp_key_index(value, key, lexical)
  length(index) == 1L && !is.na(index)
}

.oba_vp_map_values <- function(value, lexical = FALSE) {
  if (lexical && .oba_vp_wire_object(value)) {
    return(unclass(value)[["values", exact = TRUE]])
  }
  unclass(value)
}

.oba_vp_ordered_keys <- function(value, lexical = FALSE) {
  keys <- .oba_vp_key_list(value, lexical)
  if (!length(keys)) {
    return(keys)
  }
  if (!(lexical && .oba_vp_wire_object(value))) {
    return(as.list(sort(unlist(keys),
             method = "radix"
           )))
  }
  keys[order(vapply(keys, .oba_vp_text_order_key, ""), method = "radix")]
}
