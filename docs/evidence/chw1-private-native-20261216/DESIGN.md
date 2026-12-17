# Private CHW-1 native API, wire and diagnostic checkpoint

Source-only design after source archive `8ea8bf7e`; no public admission. Target is
Open-FDD PostgreSQL `16b34032255f76fc4ff527c094c1b63f6f7085bd` CHW-1, not pandas.
All 67 original source observations and their independent hand/source bytes are
immutable. This design precedes any CHW candidate execution or expected matching.

## Private entry points

Python `_chw1_candidate.run(selector, raw, admission=None)` and Rust crate-test-only
`chw1_candidate::run(selector, raw, admission)` accept the exact source-history
request shape `{pollSeconds,sourceTunerOverrides,rows}`. They return an owned
`{profileId,aggregates}` envelope plus unchanged original request bytes. Aggregates
are complete source five-field objects; source numeric outputs are decimal strings
or NULL. Empty input returns an empty aggregate array, never a fabricated group.
The test descriptor is unavailable by default; it is not a registry/card gate.
Rust module stays behind cfg(test), Python has no public reexport/runner dispatch.

The source-history adapter is explicitly named; it groups by nullable source
`equipment_id`, sorts unique UTC microsecond clocks within each group, and computes
all groups atomically. Deterministic serialization uses NULL first, then text by
Unicode scalar order; original SELECT row order is unspecified and tests compare
complete keyed sets. NULL, empty text, whitespace, and literal "null" stay distinct.
No unused binding creates a group. A separate bound facade requires an explicit
nonblank external hardware reference, declared source-unit role bindings, one
matching source identity, and strictly increasing input clocks. This facade does
not silently sort or infer site/equipment/proof/units. It is private and must not
be mistaken for public transport/schema admission.

For the source-history layer all nine referenced columns are explicit (NULL is a
value, omission is not NULL). The separately frozen missing-column SQL control is
represented by a private relation-column exclusion supplied by its source harness;
it must raise the declared source 42703, rather than fill a missing measurement.
Ordinary absent record cells are semantic column errors. Source equipment text
must not contain NUL because PostgreSQL text excludes it. Required temperature
columns may contain NULL. Numeric cells are finite binary64 or NULL; bool, object,
string and nonfinite values refuse. No source-unit conversion is performed.

## Draft private diagnostic precedence

1. Valid enabled exact private descriptor, before selector or payload. Otherwise
   `candidate_unavailable`, empty path; a poison payload is untouched.
2. Exact selector `openfdd.chw-1`; otherwise `rule_identity`, empty path.
3. Strict UTF8 JSON, decoded duplicate-key refusal at every depth, no named NaN or
   Infinity, no unpaired surrogate, maximum 96 open containers (root counts one).
   These are deliberate narrower transport rules, not invented source SQL errors.
   A finite JSON lexeme such as 1e400 in a discarded legacy alias is not globally
   rejected: only consumed numeric controls/cells must represent finite binary64.
4. Closed source-history shape, row object/identity/clock/cell semantics, per-group
   clock uniqueness. Preserve source input order for path attribution. `request_shape`,
   `columns`, `equipment_identity`, `timestamp`, and `numeric_cell` identify these
   private admission failures; no source claim is attached.
5. Source-tuner adapter: finite poll>=1 (bool deliberately refused), alias removal
   with explicit new key winning, fixed retired-key priority, then remaining tuner
   insertion order/ranges. `source_parameters` is a distinct renderer-adapter
   refusal. Its messages must be original CHW catalog/renderer messages where
   directly witnessed, not messages copied from another rule. No canonical-seconds
   conversion adapter is added before independent controls are declared.
6. Source relation binding (missing referenced column 42703), then source arithmetic.
   Eligible binary64 subtraction overflow is `source_execution_error`, SQLSTATE
   22003; overflow operands skipped by lazy CASE must not execute. Any unsupported
   codec failure is an internal invariant failure, not fabricated source 22003.

Source query planning/order beyond these observed controls is not claimed. An
atomic error yields no successful-prefix aggregates. No public error wire exists
at this stage; code/path/SQLSTATE are the private matching ABI, explanatory text
must be nonempty and not presented as an exact PostgreSQL quotation.

## Computation and reviewed primitive reuse

Both native implementations are handwritten from the original SQL and frozen
hand/source expectations, not translated from each other or generated from logic.
Keep per-group proof priority, row startup, resolved gate, lazy subtraction,
forward holds, previous-gap streak reset, current-interval confirmation and
independent active denominator phases distinct. NULL equipment deliberately does
not receive its own rp override because the source correlated equality is UNKNOWN.

Reuse openfdd_profile codec only for UTC calendar-to-integer microseconds, forward
intervals, renderer `SqlLiteral` selection, exact confirmation comparison and
PgNumeric coefficient/scale add/multiply/divide. Its division implements the same
REL_17_12 select_div_scale weight formula independently reviewed in the time source
witness. Do not reuse OA proof/skip policy or fixed-six summaries.

Source held_seconds has scale 6 when a positive EXTRACT interval is selected and
scale 1 for CASE 0.0 (last, long gap). SUM preserves the maximum selected display
scale, including zero values; conditional SUM selects held or 0.0 independently.
Hours divide each sum by 3600.0. Percent first multiplies fault sum by 100.0, then
divides by nonzero active sum; zero denominator selects literal 0.0. Missing-proof
text groups select NULL/0.0/0.0/NULL but still do not excuse earlier source arithmetic
errors. Keep actual decimal text exact, including trailing scale. The codec has
bounded coefficient/scale guards; supported CHW inputs stay well inside them.

## First verification and custody

Use all 67 original observations: the existing 57 plus first5/offline+resumed5,
with complete decimal wire/type/null/group identity and exact source SQLSTATE.
Read independent raw responses from the two immutable archives; do not run an
oracle or manufacture expected strings from the candidate. Preserve every first
actual result and mismatch before repairs; stop scientific matching at a mismatch.
Check hand rational consistency separately, not as a substitute for exact wire.
Include all seven minimum vector kinds, batch isolation/sorting/NULL quirk and
atomic errors, minimum stored subnormal, lazy overflow and wide exact clocks.

Before first candidate execution, add hand-declared admission/poison, alias order,
duplicate clock, malformed raw kind, literal wrapper object, depth/Unicode and
bound-facade controls. These are private contract controls, not new source goldens.
Run scoped Ruff/format/Pyrefly/pytest and pinned Rust1.85 fmt/clippy/private tests.
Keep every authored module below500 lines. No package build, real physical
availability fixture, card/schema registration, public export, conformance runner,
global report or performance claim belongs to this checkpoint.
