# Integrated canonical streaming and current evidence

`PreparedRuleState` now provides borrowed stepping with an explicit finite observation
capacity for the 16 canonical rules. Initialization reserves all retained outputs,
history and control cuts; stepping and declared refusals allocate and free nothing.
The original independent goldens are unchanged. See [the API contract](../../rust-streaming.md)
and [the source qualification](../rust-prepared-streaming-20261217/README.md).

The original handoff overstated the workspace total as 414. Its saved logs establish
404; the dated correction preserves the original archive and receipts. Integration
passed all 404 in one Rust 1.85 workspace run. A subsequently added AIRCx regression
test brings the current total to 405, all passing, with strict Clippy and formatting.
The safe allocation profiler remains absent from the normal dependency graph.

The AIRCx review found an existing public error discrepancy: an unsupported string
`economizerMethod` returned `invalid_configuration`, while Python and R specify
`unsupported_topology`. Three independent static controls reproduced the problem
before correction. The narrow Rust fix preserves wrong-kind errors and static
priority before malformed parameters or frame access. Both CLI and compiled WASM
now pass those controls; no detector formula changed.

Actual standard producers passed 3,405 cases across 97 IDs for each of Python and
Rust. Each also passed the separate 253-case SZVAV, 101-case minimum-OA, 66-case
chilled-water and 21-case condenser-water profiles. Their schemas, exact membership,
levels and current digests were checked before copying ten report files unchanged.
Named profiles do not promote their global contracts or canonical state semantics.

Fresh WASM passed all 1,005 independent canonical vectors and exact metadata for all
121 cards. Complete typed actuals were saved before comparison, including signed
zero and nonfinite tags. An independent saved-file review rechecked membership,
input hashes, flag domains and goldens. Canonical actuals before and after the AIRCx
error fix are byte-identical. This is compiled-runtime regression evidence, not a
new latency or cold-start qualification.

The production portal, type checks, 237 unit tests, lint and formatting pass. Three
current catalog/evidence browser checks and the mounted-base check pass. The prior
full 347-case browser run remains separately recorded; it was not repeated for
these narrow changes. The regenerated portal now shows current Python/Rust evidence
for 97 IDs each and SQL evidence for 68. Saved R, Axon and CDL reports remain stale
and are displayed as such. A fully current all-language result is still pending.

The first Rust profile wrapper attempt used an unmanaged Python without jsonschema
and stopped before cases. Correcting only PATH to the project environment allowed
the actual profile runs. Two saved-report review typos (schema filename and digest
field name) stopped before promotion and were corrected without rerunning science.
The old failed logs, exact used binaries, WASM packages, input files and source
snapshots are retained in the external proof archive pinned alongside this receipt.

This verifies the canonical streaming scope and the stated runtime checks. An
installed/extracted Rust SDK recut, retrospective streaming, wider catalog/language
coverage, final report refreshes and the remaining original workplans stay open.
Rules remain educational reference screening logic, not commissioned controls.
