.oba_ac_issues <- function(lexical) {
  check <- new.env(parent = emptyenv())
  check$lexical <- lexical
  check$items <- list()
  check
}

.oba_ac_issue <- function(check, path, code = "invalid_configuration") {
  check$items[length(check$items) + 1L] <- list(list(path = path, code = code))
  invisible(NULL)
}

.oba_ac_finish <- function(check) {
  if (!length(check$items)) {
    return(invisible(NULL))
  }
  first <- check$items[[1L]]
  for (item in check$items) {
    comparison <- .oba_ac_string_compare(item$path, first$path)
    if (comparison < 0 || (comparison == 0 && .oba_ac_string_compare(
      item$code,
      first$code
    ) < 0)) {
      first <- item
    }
  }
  .oba_ac_error(first$code, first$path)
}

.oba_ac_shape <- function(value, required, optional, path, check) {
  lexical <- check$lexical
  if (!.oba_ac_object(value, lexical)) {
    .oba_ac_issue(check, path)
    return(FALSE)
  }
  allowed <- c(required, optional)
  for (key in .oba_ac_keys(value, lexical)) {
    known <- any(vapply(allowed, function(name) .oba_ac_equal(key, name), FALSE))
    if (!known) .oba_ac_issue(check, .oba_ac_join(path, "/", .oba_ac_pointer(key)))
  }
  for (key in required) {
    if (!.oba_ac_has(value, key, lexical)) .oba_ac_issue(check, .oba_ac_join(path, "/", key))
  }
  TRUE
}

.oba_ac_field_text <- function(value, key, path, check) {
  text <- .oba_ac_get(value, key, check$lexical)
  valid <- .oba_ac_text(text, check$lexical, nonempty = TRUE)
  if (!valid) .oba_ac_issue(check, .oba_ac_join(path, "/", key))
  valid
}

.oba_ac_field_equal <- function(value, key, expected, lexical) {
  .oba_ac_equal(.oba_ac_get(value, key, lexical), expected, lexical)
}

.oba_ac_in <- function(value, choices, lexical) {
  any(vapply(choices, function(choice) .oba_ac_equal(value, choice, lexical), FALSE))
}

.oba_ac_group <- function(id) {
  if (startsWith(id, "aircx.air.")) {
    "airside"
  } else if (startsWith(
    id,
    "aircx.econ."
  )) {
    "economizer"
  } else {
    "hot-water"
  }
}

.oba_ac_binding_cohort <- function(value, unit, path, identity, check) {
  lexical <- check$lexical
  if (!.oba_ac_shape(
    value, c("cohortId", "unit", "members", "scopeProvenance"),
    character(), path, check
  )) {
    return(NULL)
  }
  .oba_ac_field_text(value, "cohortId", path, check)
  .oba_ac_field_text(value, "scopeProvenance", path, check)
  if (!.oba_ac_in(.oba_ac_get(value, "unit", lexical), unit, lexical)) {
    .oba_ac_issue(check, .oba_ac_join(path, "/unit"))
  }
  members <- .oba_ac_array(.oba_ac_get(value, "members", lexical), lexical)
  if (is.null(members) || !length(members)) {
    .oba_ac_issue(check, .oba_ac_join(path, "/members"))
    return(NULL)
  }
  prepared <- vector("list", length(members))
  for (i in seq_along(members)) {
    member <- members[[i]]
    here <- .oba_ac_join(path, "/members/", .oba_ac_digits(i - 1L))
    if (!.oba_ac_shape(
      member, c("memberId", "equipmentId", "column", "provenance"),
      character(), here, check
    )) {
      next
    }
    for (key in c(
      "memberId", "equipmentId", "column",
      "provenance"
    )) {
      .oba_ac_field_text(member, key, here, check)
    }
    column <- .oba_ac_get(member, "column", lexical)
    if (.oba_ac_text(column, lexical) && .oba_ac_equal(column, identity, lexical)) {
      .oba_ac_issue(check, .oba_ac_join(here, "/column"))
    }
    prepared[i] <- list(list(
      id = .oba_ac_get(member, "memberId", lexical), column = column,
      equipment = .oba_ac_get(member, "equipmentId", lexical), path = here
    ))
  }
  list(
    id = .oba_ac_get(value, "cohortId", lexical), unit = .oba_ac_get(value, "unit", lexical),
    members = prepared, path = path
  )
}

.oba_ac_cohort_uniqueness <- function(cohorts, check) {
  ids <- list()
  columns <- list()
  for (cohort in cohorts) {
    if (is.null(cohort)) next
    if (.oba_ac_text(cohort$id, check$lexical)) {
      if (any(vapply(ids, function(id) .oba_ac_equal(id, cohort$id), FALSE))) {
        .oba_ac_issue(check, .oba_ac_join(cohort$path, "/cohortId"))
      }
      ids[length(ids) + 1L] <- list(cohort$id)
    }
    member_ids <- member_columns <- list()
    for (member in cohort$members) {
      if (is.null(member)) next
      for (field in c("id", "column")) {
        value <- member[[field]]
        if (!.oba_ac_text(value, check$lexical)) next
        seen <- if (field == "id") member_ids else member_columns
        if (any(vapply(seen, function(old) .oba_ac_equal(old, value), FALSE))) {
          .oba_ac_issue(check, .oba_ac_join(member$path, "/", if (field ==
                                                                    "id") {
            "memberId"
          } else {
            "column"
          }))
        }
        if (field == "id") {
          member_ids[length(member_ids) + 1L] <- list(value)
        } else {
          member_columns[length(member_columns) + 1L] <- list(value)
        }
      }
      if (!.oba_ac_text(member$column, check$lexical) || !.oba_ac_text(
        cohort$unit,
        check$lexical
      )) {
        next
      }
      for (old in columns) {
        if (.oba_ac_equal(old$column, member$column) && !.oba_ac_equal(old$unit, cohort$unit)) {
          .oba_ac_issue(check, .oba_ac_join(member$path, "/column"))
        }
      }
      columns[length(columns) + 1L] <- list(list(column = member$column, unit = cohort$unit))
    }
  }
}
