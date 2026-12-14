# FC10–FC12 native integration receipt

This batch adds213 hand cases:72 FC10,71 FC11 and70 FC12. The resulting769 rule cases
cover thirteen cards: twelve of fifteen local MZVAV conditions plus flatline. Three
MZVAV conditions remain; M2 and the full workplan remain incomplete. The
[machine receipt](fc10-fc12-native.json) records scoped evidence and pending gates.

## Source and pre-native oracles

All213 literal cases were independently manually reviewed before native authorization:
Spec reviewed [FC10](fc10-draft-review.md) and [FC11](fc11-draft-review.md), and foundation
reviewed [FC12](fc12-draft-review.md). Reviews inspect CSV evidence, parameter overrides,
literal raw/confirmed arrays, held-time duration totals and all seven case kinds.
No native or numerical AST evaluator generated the expected outputs.

FC12's original214-artifact reviewed tree hash is
`cc0e7ac60912a3742934e154fcaae5840ee35b722de611dde81b739bac7dcbe6`.
One copied parameter description incorrectly referred to FC11 and absent measured SAT.
The corrected description explicitly requires current SAT and its independent mean;
the resulting tree hash is
`e113607797cb495e006f5df75046a8b657fd0a671c90852653f8fd1c4ea9e3e6`.
Restoring only that description in memory reconstructs the original hash exactly,
proving all other bytes, including140 input/expected files, unchanged. This is a prose
correction, not a retrospective numerical oracle change.

Public Addenda u/p supply comparison, state, omission, placement and default evidence.
The FC12 reviewer inspected the pinned u PDF and p reader, and independently verified
the later successful p download against its registered byte hash. P's physical page13,
printed11 confirms inclusive comparison and states2–4. Pinned Open-FDD notebook,
cookbook, SQL and registry are named variants with explicit operator/default/gate
differences; they are not silently substituted for public-source equality or state
oracles. The [LBNL audit](lbnl-buildings-g36-audit.md) provides independent operator
context rather than a card-specific predicate oracle. No ASHRAE text or compliance
certification is claimed.

## Native arithmetic and bindings

FC10 compares `abs(MATmean - OATmean)` strictly with the root-sum-square of the two
sensor allowances, in supplied state3. Both means have independent windows. There is
no fan correction. An unrepresentable literal residual is unknown, never an infinity
fault. Native SQL checks sign-aware bounds inside CASE before subtraction; both
overflow signs were hand-authored before implementation.

FC11 compares processed OAT plus its allowance strictly with current own-AHU supply
setpoint minus positive fan rise minus the supply allowance, in state3. No measured
SAT/MAT input is required. FC12 compares `(SATmean - supplyError) - fanRise` inclusively
with `MATmean + mixedError`, in states2/3/4. Equality is fault in every supported state;
supported-state changes preserve a continuously true confirmation streak. FC12 keeps
the two corrected sides separate: opposite finite temperatures near1e308 remain a
known comparison and must not be rewritten into an overflowing SAT-minus-MAT residual.

Python explicitly selects processed means/current setpoints. SQL contains handwritten
native kernels and static relation transport; no Python predicate math or AST evaluator
is introduced. Rust extracts existing role/window/state profiles and once-bound native
callbacks into private modules. Independent review compared the previous556-case
bindings: required/measured roles, state allowlists, processed/current indices, parameter
order, FC06 diagnostic delegates and option propagation are preserved. Validation,
controls, measurement histories, streaming step/finish and shared stage math remain
unchanged. Extraction is not a new generic card interpreter.

## Observed scoped checks

Python passes773 focused golden/parameter checks, including all769 goldens and four
parameter checks. SQL passes all213 new hand cases on both DuckDB and PostgreSQL;
the full isolated SQL suite passes1,668 tests in66.78s. Exact SQL/Python comparison
passes213 cases per engine for raw, confirmed, summary, every diagnostic and the full
expanded timeline. FC10/FC12 expose two actual means plus mode/test fields; FC11 exposes
the outdoor mean plus mode/test fields, giving four/three/four diagnostic arrays.
Type checks, Ruff, formatting and whitespace checks pass. The parent reports55 configured
mutants killed; this is scoped mutation evidence rather than exhaustive numerical proof.

Independent named agent reviews cover the source/oracle batches, Python kernels, native
SQL queries and Rust extraction/new bindings; parent read reviews also pass. No human
approval is implied. Final integrated Rust checks pass48 tests. The source agent separately reports its
final isolated handoff passes48 workspace tests,769 native cases,769 actual compiled
WASM cases, explicit Rust1.85.0 locked all-targets checks, strict Clippy and fmt/diff
checks. This is source-agent evidence, not an additional root rerun. The JSON binds
the377,749-byte WASM artifact and native report hashes; reported gzip size is123,589 bytes.

All556 prior expected files are independently compared byte-for-byte against PR14
head `b6f0fece`; no existing oracle changes. The JSON binds the final frozen native sources, implementation adapter/extraction
files, canonical report hashes and corpus digests after implementation paths were set.

## Final integrated and installed checks

The parent reports2,836 pytest passes and one preserved legacy skip in188.31s,48 Rust
tests, clean lint/types and validated thirteen cards, fifteen roles,21 sources,12 LBNL
pins and69 utility fixtures. This is the single completed final global run; no later
browser presentation checks imply an additional full Python run. All four canonical
runners pass769 cases; the matrix has thirteen rules and39 verified native cells.

An independent agent built the wheel from its sdist and installed it noneditably into
a fresh environment. From `/private/tmp` using `python -I`, all769 cases pass with both
pandas round-trip and builtin-float CSV loaders at zero duration tolerance, with full
output/diagnostic/timeline equality across both loaders. All thirteen bundled cards
match source through list/describe, and LICENSE/NOTICE are present in dist-info.
The wheel SHA256 is
`93ad19306b505088ba8adbc084364725ae62141647f7572e6f44fbb2e3f7d505`.
This compact-final artifact supersedes the historical pre-note and pre-compaction wheels
retained in the JSON; all thirteen raw bundled card files match checkout bytes.
The JSON records artifact/dependency/module identities and the independent receipt hash.

## Final production browser checks

The parent reports49 final compact-metadata production browser tests pass in49.4s, including all769 actual
worker cases and exact Python diagnostic parity. The unchanged fixed2000-sample FC01
worker cohort measures median/p95 0.20/0.20ms against5ms. Constant and alternating
slider-to-chart cohorts measure2.00/2.10ms and1.90/2.30ms respectively against16.7ms, with the unchanged five warmups,
fifteen timed changes, six color paths and3998 exact native display intervals. These
fixed FC01 performance fixtures are distinct from the769-case correctness run; no
unmeasured2000-sample FC10/11/12 performance claim follows.

The final web gate includes ten rule UI checks and two generic presentation regressions:
finite opposite-sign1e308 traces rescale while preserving the normal exact path, and an
empty example fabricates neither a sample nor a chart. Native output is unchanged.
These two frontend fixes follow the full global snapshot; final web checks pass49 browser
checks, six Node tests, types and lint, without implying another complete Python run.
The JSON binds the web log and Python diagnostic artifact hashes.

## Pending acceptance

Remote CI and actual public deployment for this batch remain pending. No package publication follows from the
isolated tests. The inherited PostgreSQL heterogeneous extreme-value underflow limit
remains; full finite-IEEE or timestamp-domain portability is not claimed.

The [previous batch's public acceptance](fc07-fc09-live-acceptance.md) verifies556 worker
cases and26 UI checks on `037ecdbe`; it does not accept the current FC10–FC12 batch.

## Final metadata note refresh

After the recorded visual checks, the parent corrected stale draft/pending-runtime
implementation notes on FC06–FC12 to match actual native availability. Previously
published FC06–FC09 move to revision2 for metadata only; new FC10–FC12 stay revision1.
Normative fields, kernels and all769 expected outputs remain unchanged. The full global
run above remains a truthful historical check; no additional complete pytest run is
claimed. Card validation, four reports, independent metadata review, a fresh installed
wheel from sdist and final49-browser repeat are refreshed for these notes. The compact-final
package passes769 cases through both loaders after formatting-only FC06card compaction;
all thirteen parsed card objects remain equal and raw bundled bytes now match checkout.
Final card validation and all four769-case reports pass with thirteen rules/39 native cells;
all four digests match the compact final metadata. The final49-browser repeat also passes
with the current timings above. The JSON retains preceding report/browser identities and
the earlier49.0s run as historical snapshots, separately from current compact-final proof. The prior public037ecdbe functional556/26 acceptance is
separate from this not-yet-deployed wording correction.
