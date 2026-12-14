# FC13–FC15 native integration receipt

This batch adds236 pre-native hand cases:82 FC13,78 FC14 and76 FC15. There are now1,005
rule cases across sixteen cards, covering all fifteen local MZVAV conditions plus
flatline. This completes local native condition breadth, not the full M2 acceptance,
other workplans or an ASHRAE compliance claim. The [machine receipt](fc13-fc15-native.json)
binds source/artifact identities, scoped checks and pending gates.

## Source and oracle provenance

Spec independently manually reviewed [FC13](fc13-draft-review.md) and
[FC14](fc14-draft-review.md); foundation independently manually reviewed
[FC15](fc15-draft-review.md). Every CSV, parameter override, literal raw/confirmed array
and held-time duration total was inspected, covering all seven required kinds. No
native or numerical AST evaluator generated expectations. Final documentation-only
crosswalk corrections distinguish registry numeric defaults, symbolic notebook/SQL
placeholders, cookbook function fallbacks and catalog precision. Historical and final
reviewed tree hashes remain separate; no card, figure, role or vector semantics changed.
All769 prior expected files independently reproduce their prior Git blob hashes from
raw worktree bytes, without filters or tolerance.

FC14 explicitly follows the later Addendum p minus fan correction. The earlier u plus
sign remains an edition-scoped variant; it is not silently used as the current oracle.
FC15 retains its positive included-fan correction in both public witnesses. Review of
the pinned p PDF physical page13/printed11 checks the signs and placement footnotes.
Pinned Open-FDD notebook, cookbook, native SQL and registry remain named variants with
their actual command gates, exact-port roles, defaults and persistence; corrected current
pin behavior is not mislabeled as an older reversed-drop bug. The
[LBNL audit](lbnl-buildings-g36-audit.md) supplies independent operator context, not
station geometry or dedicated-sensor uncertainty.

## Native arithmetic and qualified station bindings

FC13 requires processed SAT strictly above current own-AHU setpoint plus its allowance,
and current cooling-valve command at least99%, in supplied states3/4. The command must
be within0–100; invalid finite values make raw unknown, preserving valid histories and
activation while clearing confirmation. Valid lower commands are healthy. No feedback,
fractional normalization or inferred command gate is introduced.

FC14 compares signed cooling entering-reference mean minus leaving-reference mean
inclusively with RSS of the two allowances minus included fan rise, in states1/2.
The threshold may be negative and is not floored at zero. FC15 compares signed heating
leaving-reference mean minus entering-reference mean inclusively with RSS plus included
fan rise, in states2/3/4. Neither uses absolute value. Both guard literal subtraction
before PostgreSQL can overflow; either unrepresentable sign is unknown, never coerced
to healthy or fault. Arithmetic unknown preserves valid banks and activation but clears
confirmation. Independent means, required current evidence and shared controls retain
their existing contracts.

The four new AIR station roles are local OBA reference extensions with null exact
S223/upstream/Brick/Haystack mappings and explicit reasons. They do not assert exact
coil-port identity or use water-temperature/pipe profiles. Qualify the actual target
coil, station locations, intervening components and fan inclusion. No MAT/SAT or port
fallback is inferred; missing evidence does not prove structural absence.
Dedicated1K per-side errors and included fan0 are explicit `oba-original` commissioning
examples. Published nominal physical fan1K is a separate fact; positive inclusion needs
documented geometry. These examples are not universal instrument uncertainties or
ASHRAE defaults.

Python selects processed means and current SP/command explicitly. Rust uses handwritten
native kernels and static profiles. SQL computes predicates, signed arithmetic and
controls natively; Python transports metadata/results only. The paired rules expose
their own two means with `Reference` diagnostic suffixes plus mode/test fields; FC13
exposes its SAT mean plus mode/test fields. No extra eligibility diagnostic or generic
numeric AST interpreter is added. Independent Python/SQL read reviews are clear.

## Observed local verification

Python passes1,009 focused checks:1,005 goldens and four parameter checks in22.65s.
SQL passes all236 new hand cases on both engines and2,160 tests in90.90s; static typing,
Ruff, formatting and whitespace checks pass. Sources independently read the SQL operands,
domain guards, fan signs and reference diagnostic aliases. Exact SQL/Python comparison now passes all236 cases on each engine for raw, confirmed,
summary, all three/four/four diagnostic arrays and the full expanded timeline. This
comparison is separately executed, not inferred from passing golden summaries.

The parent reports the completed global gate passes3,567 pytest checks with one preserved
legacy skip in252.42s and51 Rust tests, clean lint/types, sixteen cards, twenty roles,
21 sources,12 LBNL pins and69 utility fixtures. All four canonical runners pass1,005
cases; the matrix has sixteen rules and48 verified native cells. The global invocation
loaded55 mutants before helper additions. A separate focused77-mutant run and targeted
Ruff/types pass after numerical freeze; no additional complete pytest run is claimed.

The source agent reports final isolated Rust51 workspace tests,1,005 native and1,005
actual compiled-WASM cases, Rust1.85 locked all-targets checks, strict Clippy, formatting
and generated types pass. All236 new cases preserve full output/diagnostics/timeline
at every chunk boundary and owned snapshot; classifier44 and independent-stage25 remain
covered. These are source-agent receipts, not a newly invented root rerun.

An independent agent builds the wheel from its sdist and installs noneditably into a
fresh environment. With `python -I` from `/private/tmp`, all1,005 cases pass through both
round-trip and builtin-float CSV loaders at zero duration tolerance. Full outputs,
diagnostics and timelines match across loaders. All sixteen list/describe objects and
raw bundled card files match checkout, with LICENSE/NOTICE present. Wheel SHA256 is
`35a3ce1c5f2bc88306db809e80ffe5c0285aff108ffb56896ce429588445aeba`.
The JSON retains sdist, receipt, interpreter, dependency and source identities.

## Final production browser checks

The parent reports60 browser tests pass; the CLI reports duration1.1m, without an exact
seconds claim. All1,005 actual-worker cases and exact Python diagnostics pass. The
unchanged fixed2000-sample FC01 worker cohort measures median/p95 0.10/0.30ms against5ms.
Constant and alternating slider-to-chart cohorts measure1.90/2.20ms and1.80/2.00ms against
16.7ms, retaining five warmups, fifteen timed changes, six color paths and3998 exact native
display intervals. These fixed FC01 performance fixtures are distinct from1,005-case
correctness; no unmeasured2000-sample FC13/14/15 latency claim follows. The JSON binds the
actual web log and Python diagnostic artifact hashes.

After the full sixty-test gate, visual review identified a reference-panel border overlapping
the operating-state label. A reference-panel-only geometry repair passes eleven focused
checks in4.8s, including actual bounding-box non-overlap assertions for FC14/15. Desktop/light
and mobile/dark captures verify the result; all original fifteen role anchors are unchanged.
This is a separate focused follow-up, not a second full-suite or performance run.

## Remaining acceptance and owner-held actions

This original local receipt preceded publication. The subsequent [public acceptance](fc13-fc15-live-acceptance.md)
records PR/main CI, deployment and actual HTTPS checks for all fifteen conditions.
Package publication, datasets, other catalogs/languages and remaining workplan acceptance
are not established by all fifteen local native kernels. The inherited PostgreSQL
heterogeneous extreme-value underflow limitation remains; full finite-IEEE/timestamp
portability is not claimed.

The owner explicitly keeps superseded-portal archival, external catalog public naming/
linking and maintainer outreach pending. No archive, public naming/linking action or
contact is performed or marked complete by this engineering receipt.
