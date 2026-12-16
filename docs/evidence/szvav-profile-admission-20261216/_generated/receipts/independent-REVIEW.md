# Explicit SZVAV profile admission review

Reviewed admission delta over f62a2a25 in the shared admission tree. This is a
scoped source/metadata review, not source-science verification or installed SDK
execution. Root owns all other changes and integration gates.

Initial HOLD finding: profile_cells set failing only after binding and nonempty subset
validation. An implemented record with a wrong authority/path/manifest or zero
own subset could remain not implemented, leaving aggregate exit status zero.
At Root's instruction, corrected profile_matrix.py and added fourteen focused
controls in test_profile_matrix_exit.py. Implemented/verified declarations now
start failing; genuinely absent/unavailable profiles remain not implemented.
Only complete valid own evidence can verify. Main exit controls use actual
profile decisions, stubbing report I/O/digest assembly rather than statuses.

The first combined run passed57. Explicit type checking then caught unsupported
pytest fixture-internals reuse and inherited heterogeneous fixture-report type
inference. At Root's instruction, extracted public build_context into the
existing test module, delegated both fixtures, described report/result shapes
with TypedDict, and marked only intentionally malformed runtime arguments with
Any boundary casts. No expected values or test semantics were weakened. The
corrected explicit-interpreter type check reports0 errors; Ruff passes. Root's
maintained whole-project types also pass. Corrected test receipt is recorded
separately when the active focused run completes; original logs are retained.

Source review: Python/Rust canonical identity and explicit profile availability
precede private/native evaluation and payload interpretation. Rust CLI gates
before opening requested files/stdin. Named APIs select the fixed derived-state
profile and introduce no request field. Available inconsistent records refuse
configuration; unavailable records refuse not implemented. Generic Python and
Rust APIs still read global capability, which remains NIM/null. Reports/digests/
matrix namespaces stay separate; global363 conditions and155 policy obligations
remain open. No new source-science coverage or global verification is claimed.

metadata-custody.json verifies all14 cards against protected preimages after
removing exactly new P/R profiles and decrementing revision. Every prior parsed
global field is identical; Rust bundled bytes and manifest hashes match actual
cards; membership references match actual pinned bytes. Python wheel hook keeps
canonical card bytes, and Rust crate-local build verifies its bundle checksums.
Fresh installed wheel/crate/CLI execution and report-currentness remain separate
gates; this review did not execute those artifacts.

Two unrelated Rust lint readability changes preserve predicate and bitwise
grouping semantics. No scientific arithmetic change was found in this delta.
No timing, push, publication or external action occurred. The aggregate defect
is corrected; no additional blocker found in the requested source/metadata scope.
