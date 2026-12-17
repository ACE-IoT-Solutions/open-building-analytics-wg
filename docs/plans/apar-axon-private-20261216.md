# AX5 APAR28 native Axon design checkpoint

Base c0f38430114d80ad85eb88279a04b824b60a981a. This is source/authority/API design,
before an Axon candidate, library build, runtime call or scientific execution.
All28 actual APAR Axon declarations stay not_implemented with null paths. No
canonical/Source registry widening, global report refresh, publication or new
runtime is part of this checkpoint. Root reviews this boundary before execution.

## Authority and independent obligations

Use the frozen OBA APAR table contract in spec/apar, its28 original definitions,
all351 current literal cases and original independent control packets. NISTIR6964
Table3.1/3.2 and section3.2.3 establish numbering, inequalities and defaults.
NIST TN1924 Table2 completes Rule18 and supports occupied modes1–5 for25–28.
NISTIR7365 supplies EWMA/timing context; the concurrent occupancy/mode clocks,
summary and reset policy are expressly OBA, not a claim to reproduce its sequential
Appendix1 clock initialization. Keep6964's1.7K and6-transition defaults, not7365's
2K/7 or swapped26/27 implementation. No GPL2016 software is consulted or reused.

All three original PDF caches were rehashed against source-pins.json. Selected
6964PDF30–32,7365PDF55–59 andTN1924PDF7–8 were read from those exact bytes using
pdftotext; these are selected sections, not entire-report review. An initial raw
TN1924 network download403 is retained; the exact original local cache was then
located and verified. No fresh-download claim or PDF is committed.

Family351 is310 original plus41 S5 cases. Actual kind totals: healthy28, fault31,
boundary38, missing118, gate_off52, gap56, irregular28. Every card retains all
seven kinds. Per-card counts and exact case/input/expected hashes are frozen in
the inventory;351 is not a per-card denominator. Literal expected files assert
raw/confirmed/summary, so they cannot alone prove full diagnostics or transport.

Retain raw88 comparisons,2 additional scalar cases,27 contexts,9 supplied modes,
6 binding and13 configuration controls,11+2 temporal traces,2 default-timing,
10 summary,3 transition-hour,5 arithmetic/eligibility,4 identifier and5 exact
operand-boundary controls. Also retain original6 Boolean short-circuit/overflow
and9 nanosecond clock controls; Python's clock overlay is the same authority,
not9 extra independent cases. S5 adds7 scalar records and1 nonconstant bank
reseed trace. Pin ingress, explicit-null/short-row, CSV-width, pointer and mixed
clock overlays. Their groups overlap: never add them into an invented disjoint
coverage total. Candidate output must never write or replace expectations.

Original frozen351 Python and351 Rust five-field captures are regression evidence,
separate from hand authority. Compare every key/array/primitive kind and binary64
bit, including signed zero; fields absent from hand expectations remain labeled
regression. Preserve raw requests, expected bytes and every new native result,
including partial failures. A passing comparator is not commissioned accuracy.

## Dedicated native API and admission order

Propose nodoc, handwritten obaAparPreflight(ruleId) and
obaAparEvaluate(request), returning exactly
raw/confirmed/diagnostics/timeline/summary. The numeric input is a Dict with
original-order timestamps and equal-length column lists, matching AparInput.
Separate explicit UTC-token/nanosecond adapters feed the same numeric policy.
The closed request has ruleId/input/aparBinding and optional params/streaming;
streaming defaults to false and any explicitly non-false value is refused after
availability. Exact unknown-root-field checks occur before scientific execution.
There is no public arbitrary predicate, AST interpreter or configurable stage.

The native facade lives at packages/axon/native/apar/api.axon. Proposed
packages/axon/harness/apar_api.py exposes evaluate_apar(repository, rule_id, input,
params=None, *, apar_binding, streaming=False) and an explicit evaluate_apar_csv
file adapter; both preflight before payload/file handling. These are private
interfaces until actual proof and Root admission, not new registered capabilities.
A small Python facade performs only typed literal/CSV transport and orchestration;
all classifier, normalization, means, clocks,28 predicates, persistence and summary
run in compiled Axon. Numeric CSV decoding is explicit ASCII lexical transport;
equipment_id stays exact text. UTC tokens remain original strings until native
clock validation/projection. No pandas, Python/Rust/R evaluator or foreign math
runs inside the adapter or container. Stable errors carry code/path/message.

Order: exact canonical apar.r01–apar.r28 identity/type and actual selected Axon
availability/path first; then batch-only; then trusted card/schema/family/policy/
rule/classifier and exact parameter/binding contract; then frame shape and own-AHU
identity; then original-order clock admission; then native scientific execution.
Static binding validation is never skipped because a value is unused. Surplus
arguments cannot configure gates. Generic canonical/Source routes remain closed
to APAR and cannot preprocess or silently fall back.

The typed Axon call receives already evaluated argument values; it cannot prevent
an arbitrary caller from running its own eager argument expression first. It
must gate before inspecting the supplied payload. The file/CSV facade separately
preflights before opening input, parameter or binding files, with actual poison/
missing-file controls. Do not label caller expression evaluation lazy ownership.

Trusted full-card metadata is generated data only and compared natively; it cannot
become executable predicate code. A reviewed private physical positive copy may
change only the precise Axon capability declaration/path and matching generated
metadata needed to invoke the candidate. Actual28 cards remain NIM. Separate
physical NIM/bad-card copies must refuse before data access. A private primitive
entrypoint has no public availability credit; no bypass flag may leak into the
public facade or normal runner.

## Binding, values and units

One exact nonempty hardware ID per batch, with stable equipment_id string labels;
no trimming, aliases, grouping or numeric conversion. Retain exact classifier/
policy IDs, finite numerically equal three tolerances, single-duct-hydronic-ahu
and explicit own occupancy. Supplied context may omit unused actuators for a
temperature rule, but cannot invent a missing h/c/d operand. Derived context and
predicate operands must use the same explicitly bound columns/endpoints.

Heating/cooling commands are0–100 percent, normalized before EWMA. Mixing uses
(command-minimum)/(100-minimum), minimum in[0,100), with no lower clamp. Minimum
may be a configured constant or an explicitly bound current column. Keep that
semantic materialization distinct from asserting a physical point exists.
Minimum outdoor fraction is independently qualified, not a damper endpoint.

Axon Boolean/text/null/NA/object/nonfinite cells are distinct from finite Numbers;
raw nonnumeric evidence is missing, not coerced. Current finite out-of-range
commands/occupancy are invalid evidence. Required-column errors, exact escaped
pointers and original row error priority must match the existing contract.
Canonical units are those on the APAR card, including absolute Celsius, K
allowances, percent command and seconds. No magnitude guess or unit conversion.
The plain numerical input contract remains untagged binary64. Any optional
Haystack-unit convenience layer must validate tags before stripping them and
must not replace/narrow that plain input route.

## Clock ownership: no Source microtick narrowing

Raw clocks accept finite strictly increasing binary64 Unix seconds. Only native
binary64 subtraction equal to60 admits a link. No DateTime/Java-millisecond
round trip, representable-microsecond/calendar restriction or interpolation may
be inserted. Existing canonical obaSeconds and Source obaSourceFloatTick are
therefore unsuitable wholesale. A cadence break resets the sequence and adds0
held seconds; the final row adds0.

Explicit UTC transport validates original ASCII T/Z-or+00:00 grammar, calendar,
at most9 fractional digits and original order before projection. Keep exact
signed integer nanoseconds using native decimal limbs or exact whole-second+
fraction pairs, never a double epoch-nanosecond coordinate. Project with truncating
signed quotient/remainder: whole plus remainder/1e9, in that order. In particular
negative subseconds cannot use floor-seconds plus a positive fraction. Compare
each original prefix and reject the earliest original/projected order failure or
changed exact60-second classification. Numeric and datetime domains cannot mix.

The original9 integer-nanosecond controls require an exact native codec; use its
signed integer domain without first parsing a huge integer as binary64. Reuse
Source limb arithmetic only as reviewed clock/transport primitives. Source UTC
calendar bounds must not silently constrain the APAR API: the actual APAR token
parser's accepted year/calendar edge (including year0000) needs an explicit
source/control resolution, not an assumption borrowed from Source.

## Handwritten numerical state

Classify current commands with strict frozen tolerances and priorities; known
unoccupied overrides missing commands. Complete valid unmatched commands give
residual mode5; unknown is never5. Classify each row independently of means.
Seed/reseed independent measurement banks and evaluate
lambda*current+(1-lambda)*previous with the displayed binary64 operation order.
Normalize command operands first. Sensor temperatures and setpoint have separate
banks; configuration/changeover terms are current parameters, not means.

Known mode change clears banks/mode clock/streak but preserves occupancy/hour
history. Unknown mode clears mode/banks/streak/hour history but preserves occupied
elapsed. Missing occupancy/cadence clears occupancy too. A missing predicate-only
role clears only its bank and rule streak; other banks/clocks continue, and no
old mean can replace required missing current evidence. Comparison overflow does
not reset valid unrelated banks/clocks; failed filter banks reseed.

Rules1–27 retain5400/3600/3600 defaults and exact boundaries. Rule28 preserves the
independent continuous-known-hour baseline, excludes initial mode entry and counts
real transitions in(now-3600,now], bypassing mode/persistence delays. No synthetic
control rows or events. Preserve all exact active/covered/fault duration and
status/reason precedence, including final zero-duration evidence behavior.

Handwrite all28 predicate branches from the pinned source/table contract. Keep
abs(h-1)<=epsilon and each displayed arithmetic/short-circuit order; no algebraic
rewrite, hidden tolerance, clamping, eager irrelevant-overflow operand or AST
execution. Rules2/18 retain denominator/separation eligibility and unclamped
fractions. Do not reuse SourceFloatMul, which rejects underflow that APAR does not
forbid, or Source decimal/SQL means/persistence/summary policies.

## File boundaries, source custody and execution gates

Proposed native/apar modules below500 authored lines each: contract/metadata,
binding, frame, clock, arithmetic, context, predicates_a/b, banks, temporal,
summary, diagnostics and API. Metadata generators copy unchanged author function
bodies into nodoc Xeto declarations; they only copy trusted definitions/units/
parameters as data. Names stay in a separate obaApar prefix. All existing canonical
bodies and102 Source functions stay byte-exact; no existing export is replaced.
Separate apar_transport/metadata/api/conformance harness modules remain transport,
provenance and comparison only. No global runner/report promotion in this batch.

Use ONLY the existing pinned Haxall4.0.7 image, current approved recipe, established
Fantom shell bootstrap and owned container name/caps. No second runtime or naming
workaround, no new Cargo build, no alternate evaluator. Rebuild private source in
a copied package with current source/library/image witnesses; do not waive mirror
or compiled-byte checks. Current primary image/library witnesses are absent after
cleanup; retained historical witness data is identified, not a fresh live-image
verification. Reestablish exact approved cache witnesses before any runtime call.

Before execution, Root must review source and concrete private physical copy.
First fixed primitive controls must establish native Number literal/rounding,
signed-zero/subnormal and full-range finite behavior; checked overflow/short
circuit; JSON numeric rather than string output; preserved null/object/list kinds;
and original nanosecond clock projection. These are unproven backend obligations,
not asserted failures or permission to narrow the contract. If native semantics
cannot meet them, record HOLD and the exact failing witness, without a fallback.

Only then run original hand controls and all351 full vector obligations through
the actual compiled Haxall library, with full five-field saved results plus the
separate P/R regression captures. Prove all28 actual NIM and reviewed malformed/
positive physical metadata, lazy file guards, unknown selectors, batch refusal,
full clocks/units/own-AHU errors, all output shapes and old31 coexistence. Keep
all first failures and complete source/binary/image/input custody. Actual private
proof precedes any later capability/matrix/report/admission decision by Root.
