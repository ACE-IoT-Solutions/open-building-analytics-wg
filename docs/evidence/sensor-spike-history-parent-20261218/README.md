# Independent SPIKE history stage verification

The private Rust history preparation stage passed eight frozen cases. These
cover stable valid-row sorting, modern one-microsecond gaps, NaT ordering and
missing gaps, discarded wide clock labels, all-missing and singleton laziness,
the plain-index scalar-conditional error, and datetime gap overflow at row one.

Root read the stage and complete raw-capture actor, authenticated the unchanged
controls, and reviewed the separately frozen offline library check and test
compilation. Both completed with exit zero and unchanged source, dependencies,
runtime, protected files and packet inputs. They emitted 350 and 67 warnings
respectively; this is not a warning-free workspace quality claim.

The actual emitted and copied test binary had SHA-256
`8f7800d306ccdf4bd44cffbb187de8fc2f5bf49e736f09e329d15ceff39b96be`,
23,405,128 bytes and mode 0755. Root authenticated that binary, the exact named
test launch and frozen inputs before execution. The once-only native test
completed with exit zero and all ten custody checks true. It captured eight
frame, eight numeric setup and eight preparation Results before comparison.

Root independently inspected the saved records and checked exact row ownership,
difference/absolute/gap bits, lazy-stage absence and both typed errors against
the frozen controls. Source exception attribution remains separately declared;
these Rust errors do not introduce new public refusal behavior. The saved
stdout SHA-256 is
`79404dc8f588759ac23567faf7707592bafd7e577e46e68842475d59ec00b2d0`.

The first parent checker mistook the numeric setup's Debug spelling `Float(64)`
for the distinct numeric-diff spelling `Float64`. Its saved first script is
preserved; correcting only that setup enum spelling produced a passing saved
review without executing the native test again.

Receipts: [compile prerequisite review](compile-prereview.json),
[actual binary and launch review](native-prereview.json), and
[independent saved result review](saved-review.json). Complete raw inputs,
compiler streams and native outputs remain in the external frozen packets
`/tmp/oba-sensor-spike-history-verification-precall-20261218` and
`/tmp/oba-sensor-spike-history-native-tests-precall-20261218`; parent scripts
remain under `/tmp/oba-spike8-parent-saved-review-20261218` and the matching
prereview paths. Portable sealing is a separate handoff.

This evidence concerns private preparation only. No full sensor API, original
124-case campaign, canonical rule admission, report refresh or release was
performed. The unfinished Rust source remains in its existing task checkout.
