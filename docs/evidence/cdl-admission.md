# Handwritten CDL admission candidate

This isolated candidate extends the reviewed `/tmp/oba-cdl1-full-20261214` prototype. The historical 76-case manifest remains immutable at SHA256 `ee46b9b0d6e2e5c443dda764e90c2e6389bdb5676012098a23af7feffe124ad9`. It bound 71 unchanged canonical M1 cases, four hand oracles written before full graph implementation, and one explicitly later submillisecond FC1 supplement. No earlier proof is relabeled as evidence of this newer CLI or parameter compiler.

The admission candidate adds a public package CLI, strict argument validation, SI metadata, functional closed parameter elaboration, standard result reports, a provenance patch and proposed CI. Validation counts for this candidate must come from its final manifest. No shared card metadata, matrix, source files or CI were changed. CDL2 AST generation remains separate and unimplemented.

## Source and reuse decision

See [the source/reuse assessment](cdl-prior-art.md) and [historical source identities](cdl0-source-review.json). The published core four crates are reused at exact 0.2.0. The public Open Control Library is linked as named prior art, with material semantics and vector-format differences; its outputs are not OBA oracles. No reusable FC1–FC15 predicate block was found in the audited pinned Buildings content. This is a scoped content finding, not an assertion about all unnamed equivalents or future releases. Maintainer contact remains owner-pending.

The source audit and three handwritten profiles do not complete CDL0's every-card expressibility declaration. The remaining thirteen rules have no runtime implementation in this package. No speculative expressibility status is added to their cards.

## Graph ownership

`src/pipeline.rs` hand-builds three standard-elementary-block composites. Proof and finite-state domain membership, startup, full-window warmup, predicate, mode/test gates, and confirmation are graph operations. FC1 uses MovingAverage; FC4 uses UnitDelay change-pulse storage; flatline uses UnitDelay plus Min/Max. `src/summary.rs` integrates graph-latched flags with standard integrators and computes coverage-floor and status precedence. No custom fault execution block or host native implementation is called.

`transport.py` only normalizes source CSV, timestamps, finite values, required columns and card parameter overrides. `src/transport.rs` projects original rows, previous held pressure, source-authorized control events and the storage clock. It reads graph outputs to serialize the result, including validity and the fixed status-code enum. It never evaluates a predicate, mean, count, streak, coverage fraction or duration summary.

## Time and validity

The published State::step API accepts variable finite nonnegative dt. Its separate aligned-step helper is not used. MovingAverage integrates its current input over elapsed time. The held-value transport therefore supplies the previous original pressure when advancing dt, while a separate current pressure remains available for required-current validity.

A time-advance step has commit=false. An original observation or allowed control event then uses a zero-dt commit=true edge. TriggeredSampler latches predicate/validity and summary flags only on that edge. Storage-only rows do not evaluate an assessment. Held flags integrate forward, so confirmation cannot retroactively count the elapsed interval that precedes its first true assessment.

Only test start/expiry and mode expiry are projected inside original intervals no greater than maxGap. Startup, averaging and ordinary confirmation deadlines do not invent observations. No control/storage row bridges an oversized original gap. The graph computes eligibility from elapsed dt and resets activation/history as specified. Predicate missingness resets the legacy window without restarting valid fan activation. Full-window readiness prevents stale stored values from influencing a newly valid bank.

Future mode evidence is compared against the original observation timestamp by the graph. A virtual event cannot rehabilitate it. Mode/test timing and projection always use the same validated parameter mapping.

FC1 has no UnitDelay storage ring and no 1 ms admission requirement. The hand supplement demonstrates exact binary submillisecond timing; public CSV ingress preserves up to nine fractional digits until conversion to f64 UTC seconds. It does not promise nanosecond or arbitrary-decimal precision.

FC4 and flatline require the f64 product of each source/event offset and window duration with 1000 to be integral. No epsilon or rounding tolerance is applied, and reconstructing seconds from the integer milliseconds must exactly reproduce the f64 input offset. Their GCD determines a storage period of at least 1 ms; the window requires 1–4096 slots. A near-boundary source time is refused rather than moved. These are explicit implementation/profile limits, not a claim of impossibility in CDL.

## Parameters and units

The semantic graph declares each card parameter with its published card default, numeric bounds and QUDT unit. Root instance assignments record the selected profile overrides. Handwritten child constants or operator parameters reference `rule.<name>` as a preserved CXF expression. The closed elaborator resolves only that qualified reference to a validated scalar; unsupported or unknown references fail. There is no arithmetic expression interpreter or implicit parent-scope lookup.

The semantic graph and the elaborated execution graph are distinct retained artifacts. The latter binds the referenced elementary parameters before published Program.compile. A direct semantic-root pressureError edit changes the compiled FC1 outcome in an independent 200 Pa/250 Pa example: error 25 faults; error 100 passes. The class declaration still records default 25.

Direct editing of every other root parameter requires profile rebuilding and fails closed. This intentionally conservative rule includes smoothing zero↔positive, finite ring topology and all maxGap/mode/test event controls. The public CLI supports their overrides by rebuilding both projection and graph from one validated mapping; it never applies only the graph half of a reconfiguration. No unused root declaration is presented as functional runtime configurability.

All root input/output connectors carry QUDT units: Pa, percent, seconds or unitless according to their SI role/stage. Boolean validity connectors are unitless. Units describe values; this package does not perform unit conversion.

## CLI, reporting and CI boundary

The package CLI accepts run or conformance. Unknown parameters, out-of-bounds or nonfinite parameters, invalid containers, missing/unknown/duplicate columns, bad CSV shapes, invalid/non-UTC/nonincreasing timestamps and unavailable runtimes have stable JSON errors and exit 2. Nonfinite sensor cells instead become missing. A failed runtime cannot reuse a previous success artifact. Conformance uses locked cargo run to rebuild changed Rust source. Before writing a report it requires the selected package source bytes and provenance helper to match the executing source package. Explicit prebuilt binary overrides are restricted to non-reporting run/debug mode.

Normal conformance honors all not_implemented declarations. The isolated --candidate-handwritten flag explicitly permits pre-admission replay of the known three, with a candidate engine label. It does not override unknown-rule claims. The conformance command writes the existing report schema, with language cdl, Level 2 case results, implementation version and actual build-time rustc/CDL runtime identity. Unsupported profiles are failing cells and yield nonzero exit; unmatched capabilities are never synthesized as green cells. Actual proof scope is the 71 unchanged M1 cases. Hand supplements remain separately identified review evidence.

The isolated provenance proposal extends only the CDL package suffix set with .jsonld, .json and .lock. Maintained CXF and Cargo.lock changes invalidate the language digest; generated build/generated/ replay graphs do not invalidate their own report. Other language digest scopes are unchanged. This helper change must be reviewed and admitted with the package before any shared matrix promotion.

The proposed workflow builds, lints, checks Rust API/CLI regressions, replays the canonical slice, independently validates emitted semantic/execution graphs with the published 0.2.0 CLI, and uploads the report and trace artifacts. It has not run on remote CI. Card capability admission, matrix integration and deployed portal presentation remain pending parent review.

## Final local receipt

The final candidate passes all 71 canonical M1 cases and the five preserved hand cases (76 total), seven Rust parameter/profile/unit API tests, and 21 Python CLI/provenance tests. The published CLI independently validates 142 canonical semantic/execution graphs, ten hand-case graphs and six stored default-profile graphs (158 total). The report validates against the actual shared report schema. Ruff checks/format, explicit Pyrefly checking (zero errors), Clippy with warnings denied and Rust 1.85 tests pass.

The [manifest](cdl-admission.json) binds exact source, default and execution CXF, executable, reports and raw local check logs. It verifies all 213 canonical vector files remain byte-identical to the historical prototype's bound source; card metadata hashes are recorded separately. The final standard report explicitly labels its pre-admission candidate mode. Remote CI and shared admission have not occurred.

No scalar parameter metadata is decorative: the semantic pressureError binding changes the actual compiled FC1 Boolean outcome after typed CXF roundtrip and elaboration. Other direct edits fail with profile_requires_rebuild. CLI overrides instead rebuild from one validated mapping. Near-grid observations on both sides of 60 seconds preserve their original f64 time and are refused by the ring profile; no rounding tolerance admits them.

The source is still handwritten CDL1. No generic AST generator, Modelica/Buildings simulation, full thirteen-other-rule verification or native diagnostic parity is claimed. The source audit, owner-held outreach and later phase gates retain their separate status.

Peer review found an uncaught overflow when JSON supplied an integer larger than f64 can represent. The corrected ingress treats both signs of 10**400 as invalid_parameter with the normal JSON error envelope and exit 2; two literal CLI boundary subcases cover this. The pre-correction candidate manifest remains archived at `/tmp/oba-cdl-peer-fix-before-20261214/cdl-admission.json` (dbd34262bb7d84751ee2ddfb35fb0d5496d0f59e091a428779c446406830d85e). This correction changes input validation only; no oracle, native fault math or shared file changed.

A second peer finding showed that a small legal ring can still require an excessive total clock projection. The candidate now preflights a conservative total bound of 1,000,000 timeline rows before any storage-grid allocation/loop, including floating-point progress allowance, and retains a final push ceiling. The literal W=1s, times 0/.001/86400s, maxGap=86400s case is rejected in the seventh Rust API test without creating its roughly 86.4 million rows. Existing verdicts and all 76 canonical/hand cases remain unchanged. This is a transport work-budget refusal, not fault math or a skipped interval. The previous manifest/source are preserved at `/tmp/oba-cdl-peer-resource-before-20261214`.
