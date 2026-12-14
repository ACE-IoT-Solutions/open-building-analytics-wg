# PR37 exact-head integration corrections

Workflow49387089573 exposed three stale global31 catalog assertions and a real
candidate-collection admission gap. The original Python/Rust/CDL logs are retained
byte-for-byte under `logs/ci-*-failure.log`. This correction changes no card,
parameter, expected vector, numerical predicate or original owned manifest.

Metadata tests now compare exact maintained catalogs while retaining explicit
31 existing native,15 Source and28 unavailable APAR identities/capabilities.
Additional unavailable families are not rejected merely by a global count ceiling.
Rust comparisons preserve exact structure, strings, Booleans and integer identity;
public numeric metadata compares finite binary64 bits without any ULP tolerance.
Numeric exponent spellings can normalize during build serialization. Independent
negative controls reject ULP drift, large integer revision drift and changed
source literal TEXT. No actual bit drift was found in the59 maintained cards.

The generated CDL runner selects only its explicit supported canonical0.2 IDs and
pipeline contracts. Mathematical expressibility metadata does not authorize APAR,
Source or future-family execution. Unavailable unsupported families are excluded
before CSV transport; an unsupported capability claim raises a typed error rather
than being silently skipped. Candidate mode still accepts a genuinely supported
canonical definition whose capability has not been promoted. Both normal and
candidate APAR-only selectors fail before Cargo and remove stale outputs; neither
writes an empty successful assessment. No exception catches transport/compiler
errors for admitted cases.

Final conformance tests, Rust workspace gates and CDL tests/replay/graph validation
are recorded in `receipt.json`. Actual Rust1418 and CDL1005 reports are refreshed
for changed package sources; the other five report digests remain current. The
matrix remains171 verified/168 unavailable/15 inexpressible across59 definitions.
The original Python APAR candidate and all351 independent expected files remain
separate and unchanged. No native APAR promotion or browser/performance rerun is
claimed by this backend-only correction; exact-head CI remains pending.
