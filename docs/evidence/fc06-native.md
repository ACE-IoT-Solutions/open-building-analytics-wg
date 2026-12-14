# FC06 native integration receipt

FC06 adds87 pre-native hand cases to the existing240, yielding327 rule cases and seven cards.
Local native MZVAV coverage is six of fifteen conditions, plus flatline; M2 remains incomplete.
The [machine receipt](fc06-native.json) binds source/report hashes, reviews and observed checks.

## Frozen source and authored meaning

The [independent source/vector review](fc06-draft-review.md) covers all87 literal cases before any
native implementation. All174 input/expected files were independently compared byte-for-byte with
the reviewed draft. Its historical tree hash is
`fa32bac3ec74290912aad70c193e6991aa432119ca259d4a5777fe568dbfe2c7`.
Authorized review/implementation metadata and presentation produce final tree hash
`69f284ce98663728e261d7da30890428cdb8c144af74067c09d2f2baad04a0ee`.
Card compaction from599 to230 lines preserved the parsed JSON object; the audit retains both card
hashes. The later parameter-symbol presentation change preserves card/native/input/expected values
and the old six stored figures/analyses, rather than replacing the historical source identity.

FC06 uses CURRENT M/R/O to calculate `100*((M-R)/(O-R))` and CURRENT active minimum/actual total
flow to calculate `100*(minimum/total)`. Independently processed R/O means supply the separation
check, default6K. Supported diagnostic states are1/4. Flows use canonical m³/s; the minimum is the
active control setpoint, never an inferred fixed design minimum. There is no airflow-station fallback.

Eligibility false means unassessed, not healthy. Exact zero denominator, nonpositive total and
negative minimum fail the guard; minimum above total and finite fractions outside0–100 remain
allowed and unclamped. No epsilon floor is imposed on a nonzero denominator. The fault compares
the absolute percentage-point mismatch against its allowance only when assessment is available.

## Context, masking and native independence

Python supplies readonly current/processed mappings; legacy mapping access still selects processed
values. KernelResult carries declared computed diagnostics. Rust uses a typed handwritten Kernel,
once-bound operand indices and four fixed diagnostic slots, avoiding per-row names, maps and
diagnostic-container allocations. This does not claim output/history buffers never allocate.
SQL computes operands, guard, diagnostics and fault natively; Python only transports fixed metadata
and SQL results. No numeric AST interpreter or automatic arbitrary-card expression execution is added.

Basic assessment gates run first: proof, supported state, finite required current inputs, complete
windows, startup holdoff and mode readiness. If blocked, all four new computed fields are null;
measurement means and mode/test diagnostics retain their own contracts. Once basically ready,
quantities remain independently visible even when the guard is false: zero denominator withholds
only the estimate, and invalid flow withholds only the target percentage. Known guard truth is
not rewritten by an unrepresentable fraction; unavailable arithmetic leaves fraction/raw unknown.

False/unknown eligibility clears confirmation while preserving measurement banks, fan activation
and active running time. Existing mode/test/gap behavior and original-versus-expanded timeline
contracts remain intact. Commissioning cannot bypass eligibility. This is handwritten native
support for this card's declared guard, not generic execution of every future eligibility AST.

## Observed verification

Python passes376 focused checks including ten new operand/kernel API checks. SQL passes744 tests,
including all87 hand cases on both engines. Exact SQL-versus-Python comparison passes87 cases per
engine for raw, confirmed, summary, all eight diagnostics and the entire expanded timeline.
Named agent reviews independently cover source/card/oracle semantics and Python/SQL/native paths.
These are agent reviews, not invented human or full-guideline approval.

The parent reports full global1422 pytest passes with1 preserved legacy skip in160.51s,37 Rust
tests,13 roles,21 sources,12 LBNL pins,69 utility fixtures and clean lint/types. Nineteen configured
mutants are killed, including six FC06 mutations of current/mean binding, epsilon/clamping and
eligibility-false behavior. This is scoped mutation evidence, not exhaustive numerical proof.

After that global snapshot, the PRESENTATION-ONLY parameter-symbol follow-up passes20 staged plus65
existing schema tests:85 targeted pytest checks and six Node tests. No new whole-suite count is
inferred. Final canonical Python/Rust/DuckDB/PostgreSQL reports each pass327 cases; the matrix has
seven rules and21 verified native cells. Later languages remain explicit gaps.

The quiet production-build browser cohort passes27 tests in21.8s and matches all327 worker vectors.
The unchanged2000-sample FC1 worker benchmark has median/p95 0.20/0.40ms against5ms; FC1 slider/chart
fixtures measure2.10/2.40ms constant and2.00/2.30ms alternating against16.7ms. Six SVG paths retain3998
exact intervals. These fixed regression cohorts are not an unmeasured2000-sample FC06 performance claim.

## Remaining acceptance

The final wheel rebuilt from its sdist passes all327 cases outside checkout, with seven bundled
rule ids. Its SHA256 is `6ca19a1348d550d68a6f9b4d768f61f6557e905d09909aa547cf1b2b2cdf695f`;
the current external receipt hash, import path and working directory are retained in the JSON.
Package publication is not claimed. FC06 remote CI and deployment subsequently passed; see [public acceptance](fc06-live-acceptance.md). Prior helper PR11 passed seven CI jobs in run49201321849 and merged as
`3f81d97`; its scope is separate. The [prior FC05 public acceptance](fc05-live-acceptance.md) verifies
240 vectors and12 public UI checks on `3bc43e5`, not this new327-case integration.

No ASHRAE/G36 compliance claim is made. Binding provenance, representative reference placement and
truthful state/control inputs remain caller responsibilities. The inherited PostgreSQL extreme-value
underflow limitation remains explicit; complete finite-IEEE/timestamp portability is not claimed.
Nine remaining MZVAV conditions, broader catalogs/languages, illustrations and release work remain open.

## Linux CSV parsing follow-up

PR12 head `a2e7189` passes six CI jobs in run49207679649; the browser job passes26 checks
and fails one exact Python/worker diagnostic comparison. Linux pandas default CSV parsing
rounds the tiny-denominator input differently from JS Number: the authored decimal rounds to binary
20+2^-20, so the hand-computable estimated fraction is exactly−629145600%. The reader now requests
round-trip float conversion explicitly in conformance, golden tests and mutation inputs. No
native formulas, card or golden files changed, and no comparison tolerance was relaxed.

The follow-up passes337 focused Python tests, lint/cards,327 canonical Python cases and27 browser
checks in20.5s. Worker median/p95 remains0.20/0.40ms; chart values are2.00/2.30ms constant and
1.90/2.00ms alternating with unchanged cohorts/budgets. The rebuilt-from-sdist wheel passes327
cases outside checkout; its SHA256 is
`6138def40b8f1d84c84ca683c6955daee8d2059e8f3db0269cc18afb306e5a0d`.
The original pre-CI wheel evidence remains historical above; corrected remote CI, deployment and public checks subsequently passed; see [public acceptance](fc06-live-acceptance.md).
