# Independent source-only large SZVAV review

Decision: CLEAR and HEAVYCLEAR for the bounded36 large hand envelope formulas. Draft reviewed: authority/szvav-large-hand,
commit873a3dcd; baseline f167fea09d64165ad29bd0715450ecf9d14758af. No native code,
SDK artifacts, candidate outputs or detector execution was read or used. The only
imported artifact is the inspected closed-form hand expander. No repository bytes
were modified. This review helper and report are temporary independent witnesses.

The source rules were derived from fcu-science.md, trace.md, transport.md,
szvav-transport.md, the immutable registry and SZ amendment v3 before comparing the
recipe claims. The current v2 authority supplies physical binding lineage, not a
replacement for deriving long-history readiness or answers.

Known proof1 retains history from row0. Every classifier has exactly one match:
H100/C0/D20/E20 gives1; H0/C0/D50/E20 gives2; H0/C100/D100/E20 gives3. Each selected
state is allowed, and every structural prerequisite is true. Every required physical
channel is distinct; referenceStations qualify the proper own installed coil with
separate entering/leaving channels. Outdoor allowances match effective eO; FC06 eO
is the effective1 default in its binding qualification. Parameters are exactly the
selected native names with no vector shorthand; all values satisfy source bounds.
All selected mean banks, and only those banks, use300s.

A constant bank cannot be ready at i0..4 because its preceding observed duration is
less than300s. At i5 the five full positive intervals cover the entire window.
Their chronological binary64 sum divided by300 is exactly the scalar for every
recipe value (12,18,20,20.5,10). Thereafter each sliding window has the same constant
coverage. At cuts330/390 the chronological positive overlaps are30,60,60,60,60,30;
these inputs also yield the same exact mean. Current evidence is present throughout.
No readiness deadline creates a cut. FC04 has no banks; known baseline at0 adds no
transition. The first full known-running hour is row60; its count and all subsequent
left-open counts are0. Elapsed time is sufficient here because there are no resets,
unknown states, proof failures or gaps.

Hand primitive anchors for false post-readiness predicates, FC02..15 respectively:
23<9;17>21;0>7;21<=17.5; guarded(false OR false);20<19 AND100>=99;
0>5;19>20.5;0>5;21<18.5;18.5>=23;20>21 AND100>=99;0>=4.5;0>=5.5.
Each is false. FC15 subtraction order is HL-HE, which is0 for the specified pair.
The thermal FC06 primitive is exactly100*((18-20)/(12-20))=25, not a reordered
expression. Station100*(1/4)=25, minimum100*(1/4)=25, derived total(50*8)/100=4.
All four selected method/total pairs are present and eligible. The mean guard8>=6
is true; distance2>6 and absolute percentage difference0>30 are false. Both branches
are functional. Before readiness the mandatory shared mean guard is unknown, so
known current fractions cannot rescue raw. FC07/13 current full-command100>=99 is
true, leaving their unknown mean operand unresolved. There is no masked branch
failure to invent a reason. All other noncounter recipes similarly require their
unready means; FC04 instead requires its complete hour.

Normal mode age starts3600, exceeding1800; startup0 adds no delay. Disabled test-1
stays disabled. The cut recipe enables test[330,390), splitting row5 and row6 at
30seconds with labels test_start and test_end. It creates two genuine additional
segments, hence N+1>N while trace arrays retain N. At both cuts ready means and
normal mode maturity preserve false raw. False and unknown clear confirmation;
there is no true streak to mature under either alarm delay1800 or test delay0.
Suppression0 yields false operatorSuppression and exposes all assessed false values.

Thus K5 (K60 counter) initial rows have all three truths null and the appropriate
measurement/history warmup reason. Later truths are false with null rawReason.
State remains known with null reason; counter is null before60 and0 afterward,
noncounters always null. HeldSeconds is60 on rows0..N-2 and0 on the final row;
no final-row segment exists. Active duration is60(N-1), covered60(N-1-K), fault0.
For N2000 this is119940 active,119640 normal covered or116340 counter covered;
for N100000:5999940,5999640 or5996340. Positive coverage with floor0 yields pass/null;
initial warmup reasons cannot outrank it. Every segment duration contributes once.

Clock translation delta86400*s preserves all relative windows and mode age because
both timestamps and actual mode-change evidence translate. Enabled start translates;
disabled-1 does not. Mode expiry delta-1800 always precedes first observation delta.
The test cuts remain at row5/6 offset30; each lies inside an eligible interval.
At s100000 first timestamp2243-10-17T00:00:00Z and last100k observation remain valid
Gregorian years and exact60s spacing. Enabled start8640000330 and mode8639996400
are finite exactly represented integers. Different s changes request bytes, while
held offsets and truth/duration answers stay invariant. Deep copies and newly built
arrays allocate fresh requests; sharing immutable scalar values is harmless.

The expander implements these closed formulas without parsing registry logic or
invoking any detector. Its hardcoded supported class is explicit. Recursive schema
references were locally inlined, including list-index JSON pointers; no network
resolution was needed. Full recursive schemas validate shape only, supplemented by
source membership/bounds/classification and the derivation above.

Limit: finite constant healthy histories and two benign real control cuts only.
This is independent hand authority, not native conformance, supplied-state closure,
commissioned controls or licensed source verification. Educational reference screening
logic only. No prior first HOLD or old expected bytes were changed.

Completed independent checks: all36 full request/expected envelopes recursively schema-validated
at sample100000, including every100000-row array and segment object. All18 recipe
parameter/bank membership, bounds, allowed states and structural prerequisites passed.
All65 pinned source/draft file hashes matched. Summary sums and segment membership
passed for all36 expansions. Python3.13.14; Ruff check/format passed; pyrefly0 errors.
No native execution is authorized by or performed in this review. Root owns the next gate.

## Appended schema-validator clarification

The original CLEAR/HEAVYCLEAR receipt above is preserved. The phrase "recursive
schemas" describes complete recursive constraint closure validation, not certification
of a general Draft2020-12 validator. Exact tool: fastjsonschema2.22.3. Compile options
were defaults: handlers={}, formats={}, use_default=True, use_formats=True,
detailed_exceptions=True, fast_fail=True. No remote handlers were invoked because
all references were locally expanded before compilation.

Its compile docstring advertises Draft04/06/07, whereas inspection of the installed
_get_code_generator_class shows an unrecognized2020-12 URI actually selects
CodeGeneratorDraft2019. That class inherits CodeGeneratorDraft07 and only adds
UUID/duration format regexes. This package must not be described as implementing
Draft2020-12. This clarification corrects that potential interpretation of the receipt.

A schema-aware recursive audit of both original roots followed all30 reference
occurrences, including JSON Pointer fragments. There are no reference siblings to
lose during local substitution. The full keyword inventory is recorded in
schema-clarification.json. Assertion/applicator keywords are type, properties,
required, additionalProperties, propertyNames, allOf, oneOf, if, then, items,
minItems, uniqueItems, const, enum, minimum, maximum, exclusiveMinimum, minLength,
and pattern. All belong to the implemented Draft07 common subset and retain their
relevant2020-12 semantics here. All items schemas are single schemas; there are no
tuple-array forms. The remaining keys are $schema/$id metadata, $ref resolved by
local substitution, and description annotations.

There are no unevaluatedProperties/unevaluatedItems, dependentRequired/
dependentSchemas, prefixItems, contains/minContains/maxContains, dynamic/recursive
anchors or references, vocabularies or format assertions. No unsupported2020-12
construct is silently relied upon. No default keyword occurs anywhere in this
closure, so use_default=True cannot insert defaults or mutate these requests or
expected envelopes. It only enables behavior whose triggering keyword is absent.
The exact inspected fallback generator and supported-constraint closure therefore
suffice for these36 checks; no general Draft2020-12 claim is made and no rerun or
reference-validator substitution was necessary.

The appended audit helper remains under500lines and passes Ruff/pyrefly. No native
code/output was read or executed; no expectations or earlier receipt text changed.
