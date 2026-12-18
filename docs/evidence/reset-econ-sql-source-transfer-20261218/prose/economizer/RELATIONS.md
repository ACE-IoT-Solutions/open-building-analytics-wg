# ECON6 native relational ABI — source draft, unexecuted

`ec_history` is the complete required/optional binding projection, not an inferred canonical
column fallback. Optional absent mappings remain NULL even when an unused column has a familiar
name. Row_id is original index; exact microsecond ticks strictly increase. Identity never enters
a native TEXT column until its unresolved transport table is settled; no label normalization.

`ec_weather` holds independent per-variable native MAX duplicate observations. A latest timestamp
not after the current history tick and age<=1500seconds can fill a NULL history weather cell.
Nonnull history values win; no interpolation, external fetch, or synthesized dewpoint.

`ec_ready` carries resolved source roles, proof_active and assessed. All IDs first own the
optional proof gate. Five IDs additionally require status-first fan ON plus N current-inclusive
all-on rows. ECON-2 owns neither fan nor startup gating. Gaps do not reset the startup ROWS bank.
`ec_parameters` contains original rendered constants and confirmation text; native parameter
staging happens with its own early wire-refusal proof, separate from rule execution.

`ec_raw` yields original row_id,tick,proof_active,raw_fault BOOLEAN and range_error BOOLEAN.
ECON-4/5 will use explicit materialized selected operation stages. The full array must be fetched
with typed diagnostics before any range_error becomes the original whole-call 22003 error;
never publish a partial successful body or replace a failed row with false.

Forward holds and current-inclusive streaks use exact integer microseconds and the same source
3600second boundary as RESET/TRIM. Summary suppression preserves diagnostic arrays. The eventual
output is the exact five-key rich result, not a canonical series-only projection. Source NUMERIC
text and correctly rounded common seconds originate in exact totals independently.

These files have not run through a SQL parser or backend. Columns/parameter aliases are a draft
internal ABI and need exact source-role map closure before package qualification.
