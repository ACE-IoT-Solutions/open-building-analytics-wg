# FC07–FC09 native integration receipt

This batch adds229 hand cases:76 FC07,78 FC08 and75 FC09, bringing the previous327
to556 across ten cards. Local native MZVAV coverage is nine of fifteen conditions,
plus flatline. Six MZVAV conditions remain; M2 and the full workplan remain incomplete.
The [machine receipt](fc07-fc09-native.json) records hashes and scoped checks.
All scoped local gates below pass; remote CI and public deployment remain pending.

## Oracle history and source boundary

Independent named agent review covered all initial76 FC07,76 FC08 and75 FC09 literal
inputs, expected arrays and duration totals before their native implementations.
The [FC07](fc07-draft-review.md), [FC08](fc08-draft-review.md) and
[FC09](fc09-draft-review.md) source receipts retain public-source locators and exact
reviewed tree hashes. No numeric AST or native evaluator generated these expectations.
All327 previous expected outputs match `14edf96` byte-for-byte in the current
checkout; the JSON records this independent comparison.

FC08 subsequently exposed a finite-input overflow: opposite-sign temperatures near
1e308 make the literal corrected SAT minus MAT unrepresentable. Two independently
hand-authored supplements were reviewed after the initial implementation and before
the corrective Rust edit. They are explicitly post-initial-native evidence, rather
than being relabeled pre-native. Original76 input/expected bytes remain unchanged.
Both supplements expect three null raw/confirmed values,120 active seconds, zero
covered/fault seconds and `no_coverage`. Historical and supplemental tree identities
are retained separately in the JSON.

The [LBNL audit](lbnl-buildings-g36-audit.md) supplies independent operator/control
context. Public addenda and representative Open-FDD source supply the card-specific
comparison and placement evidence. No ASHRAE text, compliance certification or complete
guideline implementation is claimed.

## Handwritten native behavior

FC07 compares the independently processed SAT mean with the current own-AHU supply
setpoint minus its allowance, and requires current heating command at least99%.
The temperature comparison is strict; the command boundary is inclusive. Commands
outside0–100 make assessment unknown, preserving measurement history and fan activation.
Valid lower commands are healthy. The supplied diagnostic state must be1.

FC08 compares `abs((SATmean - fanRise) - MATmean)` strictly against
`sqrt(supplyError*supplyError + mixedError*mixedError)` in supplied state2.
SAT and MAT have independent windows. Positive fan rise is subtracted before absolute
value; equality is healthy on either side. Unrepresentable literal intermediates yield
unknown, without clipping or reassociation. PostgreSQL bounds are checked inside CASE
before subtraction, preventing its overflow exception. Bounded error parameters keep
the root-sum-square threshold arithmetic safe.

FC09 compares processed OAT minus its allowance with the current own-AHU setpoint
minus positive fan rise plus the supply allowance, strictly, in supplied state2.
It requires no measured SAT or MAT column. The SAT allowance is a parameter on the
setpoint side, not an invented measurement. Only bounded small offsets are applied
to each side; no subtraction between two large measured temperatures is introduced.

All three use the existing independent-window/control pipeline. Python binds current
and processed operands explicitly; Rust binds native operand indices; SQL uses native
views and CASE/comparisons. SQL Python code transports fixed metadata and results and
does not evaluate predicates or AST arithmetic. Startup, mode/test events, current
validity, confirmation, elapsed summary and original-only diagnostic contracts retain
their existing scope. No new generic arithmetic interpreter is added.

## Observed checks

SQL passes all76 FC07,78 FC08 and75 FC09 hand cases on both DuckDB and PostgreSQL.
Exact comparison with Python passes raw, confirmed, summary, every diagnostic and the
full expanded timeline for each case on each engine. Diagnostic surfaces are three
fields for FC07, four for FC08 and three for FC09: actual measurement means and
`modeSuppressed`/`testModeActive`, without an extra eligibility field.

The final isolated SQL suite passes1,222 tests in50.27s, including previous rule,
classifier and independent-stage coverage. Focused checks separately pin RSS equality
on both sides, preserved means with overflow, current setpoint versus averaged outdoor
air, and absence of measured SAT/MAT requirements for FC09. Explicit Python type checks,
Ruff, formatting and whitespace checks pass. These are scoped local checks; remote CI remains pending.

Named agent reviews cover all source/oracle batches and Python/SQL bindings, including
the revised overflow guards; parent read reviews also cover the Rust bindings. These are agent reviews, not a human
approval claim. The inherited PostgreSQL heterogeneous extreme-value underflow limit
remains; complete finite-IEEE or timestamp-domain portability is not claimed.

The parent reports2,174 root pytest passes and one preserved legacy skip in178.47s.
Lint/types, ten cards,15 roles,21 sources,12 LBNL source pins and69 classifier/stage
fixtures pass;37 configured mutants are killed. This is scoped mutation evidence,
not exhaustive arithmetic proof. Final Rust fmt/Clippy/all-workspace checks pass44 tests.
The initial global Rust fold had43 tests because the reviewed standalone12-line FC09
source test was not yet copied. The parent copied it exactly and reran the Rust gates;
no production/native/expected change or additional full pytest run is implied.

## Installed artifact

After the final metadata correction, an independent agent built the wheel from its sdist and installed it into a fresh,
noneditable environment. With `python -I` from `/private/tmp`, all556 golden cases pass
through both pandas round-trip CSV parsing and builtin-float parsing with zero duration
tolerance. Full outputs, including diagnostics and expanded timelines, match between
loaders for all556 cases. All ten bundled cards match source through list/describe;
LICENSE and NOTICE are present in dist-info. The wheel SHA256 is
`5e078fc34b89302093af07478951aa6ce884a462e8cc216d592c387c8e4b7185`.
The earlier wheel remains historical in the JSON, superseded by this final metadata artifact.
The JSON retains module/interpreter/dependency paths and versions, artifact hashes,
case counts and the independent external receipt identity. No publication is claimed.

Final Python, Rust, DuckDB and PostgreSQL reports each pass556 cases; the matrix has
ten rules and30 verified native cells. An earlier matrix check exposed null implementation
paths on the new cards. The parent supplied the nine actual existing native paths,
then repeated card validation and all four conformance runners. This metadata correction
changed no kernels, expected outputs or rule logic. The JSON binds final report hashes
and corpus digests, and the final installed wheel contains these corrected cards.

## Production browser verification

The parent reports the quiet final production gate passes37 browser tests in31.4s,
including all556 actual-worker cases and exact Python diagnostic comparison.
The unchanged2000-sample FC01 worker cohort measures median/p95 0.20/0.20ms against5ms.
The fixed slider-to-chart cohorts measure1.90/2.20ms constant and1.90/2.30ms alternating
against16.7ms, retaining six color paths and3998 exact native display intervals.
Warmups, timed cohorts and budgets are unchanged. These FC01 performance fixtures are
distinct from the556-case correctness run; no unmeasured2000-sample FC07/08/09 latency
claim follows. The machine receipt retains the final web log SHA256.

## Pending integration gates

Remote CI and actual public deployment for this batch remain pending in this receipt.
No package publication or new public acceptance is inferred from the local native tests. Prior [FC06 public acceptance](fc06-live-acceptance.md)
is a separate327-case historical scope on `14edf96`, covering seven public pages
and16 UI checks.

The generated ten-row public matrix reaches599 lines. A final maintenance follow-up adds its
exact path to the length scanner's generated-artifact exclusions, with the generating script
identified in a comment. Authored files retain the500-line cap. Scanner, Ruff and Pyrefly checks
pass; no native, card, matrix or package bytes change and no extra whole-suite run is inferred.

PR14 subsequently passed all seven CI jobs and deployed as `037ecdb`; actual public556-worker
and26-UI verification passes. See the separate [public acceptance](fc07-fc09-live-acceptance.md).
This later evidence supersedes the earlier pending remote/public state without claiming publication
of the Python wheel or completion of M2.
