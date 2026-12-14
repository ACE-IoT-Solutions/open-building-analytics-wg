# Isolated handwritten Rust APAR candidate

This freeze adds an unregistered Rust module and isolated integration harness.
No pre-existing tracked file, public dispatcher, capability, card, golden
expectation, package version or conformance report is changed. It is a candidate
for subsequent reviewed integration, not a verified public implementation.

The author read the frozen source/operational contracts and hand controls before
implementation, and did not read Python numerical code. The first execution of
the 351 rule vectors passed raw, confirmed and summary expectations. A subsequent
full-output comparison found an extra null transitionCount diagnostic on rules
1–27; the agreed static diagnostic contract restricts that key to Rule28. Removing
that extra key made all five fields bit-exact across all351 observed captures.
The expected arrays remain independently authored and unchanged.

All16 isolated test functions pass, including351 original cases,88 pointwise
comparisons,2 scalar supplements,27 derived/9 supplied context controls,
11 abstract temporal-stage traces,2 published timing traces,10 summary traces,
3 transition-hour traces,5 arithmetic/eligibility and2 supplementary temporal
controls,6 binding and13 configuration controls,6 independently authored Boolean
overflow controls and9 independently authored datetime projection controls.
The stage harness deliberately uses a test-only positive-temperature comparison
contract; those abstract traces are not new catalog vectors or public overrides.
The Rule28 early internal counts are not exposed before its known-hour gate.

One actual candidate defect found by the additional binding controls was the
refusal code for uniform wrong hardware: it now reports equipment_identity_mismatch;
mixed or invalid labels retain mixed_equipment. No numerical output changed.
Harness-only failures (JSON numeric spelling, unused Rule28 stage parameters,
historical parameter names and incorrect role spelling) are retained in raw logs.

Rust stable and minimum1.85 each pass all16 tests. Formatting and clippy with
warnings denied pass. The normal workspace and installed/WASM/public API gates
remain pending current-base integration; the candidate base predates PR37's
catalog-test corrections. No performance claim is made.

The raw numeric API accepts typed finite binary64 Unix seconds. The explicit
nanosecond adapter preserves original order and exact60-second classification
when projecting to that API, or refuses the earliest offending original row.
It uses signed quotient/remainder projection for negative subsecond coordinates.
The nine original hand controls and separate Python overlay are independently
reviewed evidence; no evaluator produced their expectations.

Observed Rust/Python captures are regression/parity evidence, not a source oracle.
compare.py checks all keys, shapes, Boolean/null/text values and every numeric
binary64 bit, including signed zero. The original Python capture hash remains
23dd5087fc7b44c97ca86308284e8470a0fd950897a84d7dd2b1d722fcafbf4a.
