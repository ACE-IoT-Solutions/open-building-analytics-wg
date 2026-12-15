# Six AHU screening rules: private Python candidate

This candidate implements the separately frozen
`openfdd-ahu-screening-postgres-16b34032-v1` contract in handwritten Python.
It is not registered in the public dispatcher, package capability declarations or rule cards.
The original fifteen-rule Source profile is unchanged.

The initial implementation and read-only test harness were frozen in `initial-implementation-freeze.json`
(SHA256 `630f447b62151b01163b983531d8b9324c3491eec3497e53f4e71b2c9fbc8335`)
before their first candidate evaluation. That first run passed all 256 controls. Historical
copies of all thirteen files are retained, with their path mapping in `initial-history.json`.

The subsequent boundary overlay catches an admitted-codec confirmation wire underflow as
`ScreeningError(code="invalid_parameter", path="/params/confirmationSeconds")`; the original
leaked `CodecError` witness and preceding hand expectation are retained. Unknown parameter
errors use the same configuration code, and binding values are explicitly checked as strings.
No predicate, forward-hold, confirmation or summary equation changed after the initial freeze.
Two later type annotations/constructor argument clarifications close static typing only.

## Private API and transport

`evaluate_candidate(rule_id, frame, params=None, *, screening_binding=...)` accepts the six
`openfdd.*` IDs. The DataFrame index must carry explicit UTC ISO tokens, explicitly UTC
calendar objects, or admitted uniquely reconstructible binary64 second coordinates. Exact
microsecond ticks govern holds and confirmation. RangeIndex is not inferred as time.

The binding has exactly `equipmentId`, identity `sourceRoleColumns` and nonempty
`resolvedProofProvenance`. Required roles must be mapped and present; optional unmapped
roles are NULL even if an extra frame column has that name. Explicit mapped optional
columns must exist. Supplied equipment labels must be strings exactly matching the binding.
No proof resolver, role alias, percent guess or quality range filter is inferred.

Canonical parameters are finite real binary64 numbers in the frozen bounds. Confirmation
seconds pass through the specified one-way seconds/minutes/rendered-seconds conversion.
The optional `csv_frame` test transport preserves UTC clock tokens and equipment strings,
checks row widths and headers, and parses only portable ASCII decimal measurement cells.
The kernel boundary itself is the typed DataFrame, not a CSV or alternate clock column.

Every successful result has exactly the five frozen fields: profileId, raw, confirmed,
summary and sourceSummary. The three-member versus four-member source summaries and
nullable empty grouping remain exact. Their NUMERIC values are decimal strings. Common
SI counters project underlying integer microsecond totals once, without an hours round trip.
Arithmetic overflow refuses the whole batch with source_execution_error/sqlstate22003.
There are no invented execution diagnostics and no partial output arrays on refusal.

## Verification

- First run: 256 passed, including 163 original cases, 20 accepted supplements, 16 required
  column refusals and 57 typed parameter refusals.
- Final focused candidate checks: 293, including 37 additional clock, binding, ownership,
  binary64-bound and CSV controls. The combined run with the existing 1,418 public golden
  cases and four existing parameter checks passed 1,715 tests.
- Development and installed-wheel runs each compare all 179 successful five-field outputs
  by strict keys, Boolean/null/string types and numeric binary64 bits; four batch errors
  are checked separately. Both observed JSONL files are byte-identical.
- Capture re-enumerates and hashes all evidence files in the three frozen input trees before
  and after execution, rejecting additions, deletions or changed bytes.
- Ruff, formatting and focused Pyrefly checks pass. No dependency was added.

`capture.py` writes observed outputs only, never expected values. All expectations remain
from immutable original 155fc32 and accepted supplementary 0e4920 evidence. The original SQL
renderer, pandas twin, production Source predicates and any generic numerical AST are never
called. Only the already admitted number, literal, clock and formatting primitives are reused.

The sdist was built into a wheel and installed to an owned target with dependencies reused
from the locked isolated interpreter. An actual `python -I` capture verifies imports came
from that installed target. This is not a fresh dependency-resolution environment or a
normal public SDK/conformance admission. Independent implementation review is still required.
