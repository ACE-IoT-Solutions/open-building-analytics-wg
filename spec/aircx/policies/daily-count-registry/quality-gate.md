# Daily quality and skipped comparisons

Root approved this additive output convention before daily whole-case authoring.
It preserves the prior proposal, 121 abstract controls and seven-case checkpoint.

A completed date with data_gap, incomplete_day, missing_evidence,
no_eligible_data or insufficient_count remains not_assessed. Its range comparison
component is not_evaluated with that primary quality reason. This is a skipped
comparison, not an inferred healthy/fault result.

Retain finite ranges actually supported by eligible observed target data, and
retain the factual count metrics. Zero eligible target observations cannot
produce an invented zero range. If actually observed extrema cannot produce a
finite range, qualify that range unavailable/arithmetic_unavailable rather than
forcing an exception or replacing the primary known day-quality reason.

A date not closed by an original next-date timestamp remains pending/incomplete_day.
No EOF comparison or completed record is fabricated. Pending qualityIssues retain
observed evidence problems and the incomplete_day flag; closure-only count gates
are not manufactured as additional EOF decisions.
