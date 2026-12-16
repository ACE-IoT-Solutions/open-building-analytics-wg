# Native R APAR28 plan for review

No numerical source or execution has started. Use a new isolated branch from a
Root-approved source commit. Handwrite idiomatic R from spec/apar, pinned source
expressions and original controls. Do not copy/translate Python or Rust kernels,
interpret a numerical AST or call another implementation. Frozen Rust tests are
an index of original controls, not implementation templates.

## Public boundary and clock ownership

Propose exported oba_run_apar(rule_id, inputs, binding, params=list(),
streaming=FALSE), returning exactly raw/confirmed/diagnostics/timeline/summary.
Numeric API inputs have original-order finite binary64 timestamps and uniquely
named equal-length raw typed columns. JSON number/logical/string/null/object/
array remain distinct; do not coerce TRUE, numeric-looking text, factors or
classed objects to numerical evidence. Empty arrays and null fields retain shape.
Equipment_id stays an exact string, with no aliases or numeric conversion.

Propose adding optional apar_binding=NULL after existing arguments of oba_run
and oba_run_with_diagnostics. Select APAR before canonical preprocessing, then
bridge to established data.frame results plus all three attributes. Existing
family signatures/semantics remain unchanged. Raw numeric clocks are explicitly
binary64-domain input. APAR must not implicitly as.numeric(POSIXct) or parse all
timestamps through POSIXct; that can erase original timing evidence. Explicit
UTC-text/CSV transport owns exact original precision/order before projection.

Retain original datetime-projection, negative-subsecond, ordered mixed-clock
domain and earliest-error controls. Use exact integral seconds plus fractional
digits for original-clock comparisons, never epoch nanoseconds in R doubles.
Project with the contract's signed quotient/remainder; reject changed exact60
adjacency or projected duplicates/order. Preserve raw binary64 clock semantics
separately. Mixed kinds cannot silently become a homogeneous character/numeric
vector. Any representational ambiguity is a HOLD, not an R-only timing exception.

Trusted rule/card availability first, then batch-only and configuration/binding,
then shape/hardware identity, original clocks and row execution. Stable typed
code/path/message errors include original numeric row priority and escaped JSON
pointers. Keep public admission closed until proof and review; isolated candidate
tests do not justify optimistic capability metadata.

## Handwritten implementation responsibilities

Split modules below500 authored lines: API/contract/binding/context/input/clock,
temperature/command/fraction predicates, checked arithmetic, independent banks,
temporal state, transition counter, summary, diagnostics. Use preallocated vectors
and explicit batch-local named state. No caller mutation or process-global cache.
Registry supplies descriptive identities/roles, never executable arithmetic.

Preserve displayed binary64 operation order, abs(h-1)<=epsilon, scalar short
circuit, Rules2/18 eligibility, unclamped fractions and normalization before
lambda*current+(1-lambda)*previous. Do not evaluate irrelevant overflow operands,
rearrange arithmetic, add tolerances, clamp values or substitute healthy results.
Track arithmetic failure without clearing valid unrelated banks/clocks.

Independent bank holes reseed locally; current required inputs cannot borrow old
means. Implement concurrent occupancy/mode clocks and precise known-mode,
unknown-mode, missing-occupancy and cadence reset distinctions. Rules1–27 retain
5400/3600/3600 default boundaries. Rule28 preserves independent original hour
baseline, real changes in (now-3600,now], entry exclusion and bypassed persistence.
Only exact60 forward links contribute duration; final row contributes0. Preserve
all documented active/covered/fault/status/reason precedence. No synthetic rows.
Do not reuse G36 classifier/clock/smoothing policy or Source microtick codec.

## Independent authorities and complete-result proof

The351 literal cases are frozen310 plus41 S5 additions. Their expected files
directly assert raw/confirmed/summary, not full classifier/ingress/diagnostic proof.
Original controls beneath docs/evidence/apar-intake include:

| File | Count | Obligation |
| --- | ---: | --- |
| raw-comparison-oracles.json |88| All28 comparisons/boundaries |
| card-authoring-supplement.json |2| Nonboundary comparisons |
| context-oracles.json |27| Derived context, normalization, reasons |
| supplied-mode-oracles.json |9| Qualified supplied context |
| review-supplement/binding-controls.json |6| Binding/configuration |
| configuration-controls.json |13| Hardware/config/clock code and pointer |
| temporal-oracles.json |11| Independent means/clocks/reset/persistence |
| review-supplement/temporal-oracles.json |2| Temporal supplements |
| default-timing-oracles.json |2| Default concurrent timing |
| summary-precedence-oracles.json |10| Status/reason/durations |
| transition-hour-oracles.json |3| Rule28 baseline/window/count |
| arithmetic-eligibility-oracles.json |5| Arithmetic, banks and clocks |
| identifier-clarification/controls.json |4| Identifier semantics |
| boundary-addendum/operands.json |5| Exact displayed operand boundaries |

Also retain apar-rust-candidate/boolean-controls/controls.json (6 independent
short-circuit/overflow witnesses), clock-controls/controls.json (9 original clock
projection controls), apar-python-clock-overlay/hand-controls/controls.json
(same clock authority, not9 new independent witnesses), apar-s5-supplement's7
scalar records and1 nonconstant bank-gap-reseed oracle. Inventory and pin native
admission ingress/CSV-width/pointer/mixed-clock overlays, including explicit null
versus short row and original/projected link changes. These groups overlap; do
not report their sum as disjoint cases. Browser typed-array ABI proofs cannot be
counted as R execution. Test-only stage predicates never become a public override.

Original hand controls establish independent diagnostic means/transition counts
and stage behavior. Additionally compare all351 complete outputs against pinned
preexisting P/R captures: exact five fields, identities, keys/lengths/kinds/null/
Boolean/text and binary64 bits including signed zero. That is regression evidence,
especially for fields absent from golden expected files. Never generate expected
values from the candidate or replace the independent hand obligations with parity.

Native signed-zero bits must survive APAR JSON transport. Audit ordinary jsonlite
serialization; if it collapses -0, add a narrowly scoped lossless writer rather
than relaxing comparisons or changing unrelated transports. Explicitly cover
all five fields on empty inputs and correctly shaped null diagnostic arrays.

## Installed admission and execution gates

Extend installed conformance/evaluate.R and run.R plus utility capture tooling
for explicit binding paths and fixture aparBinding. Preserve installed runtime,
function/card/helper/CLI provenance before and after calls, including mismatched
source/helper/card negatives. Exercise both direct native API and frame/CLI route,
all raw JSON kinds, malformed shapes, invalid binding/parameters, timestamp order
and clock-domain priority. No generic preprocessing may erase these distinctions.

After Root reviews the plan and concrete source, and quiet holds are released:
bounded unit/hand controls,351 literal cases, strict five-field regression,
package lint/check and current+previous installed API/CLI conformance plus existing
R tests. Private isolated install library; no shared generated files/env sync.
Preserve first failures separately, including setup failures before package check.
No timing, browser/WASM rebuild, publication or scientific witness edits.

Only after numerical/installed proof and independent review, update R capability
for28 existing draft cards and refresh declared package/catalog/matrix outputs
from actual conformance. Other targets, definition/source review status, rule
math and all expected bytes stay unchanged. Integration/push remain separate.

For review: approve source baseline and API/adapter names before implementation.
Original clock representation/rounding and JSON signed-zero are explicit gates,
not waived as language differences. This plan has only inventoried controls;
pin all authority/source hashes before implementation and after proof.
