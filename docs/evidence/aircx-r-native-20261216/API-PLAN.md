# Native R AIRCx17 design checkpoint (source only)

Base `c9886a5948c4d6dbdf7970b2cdbaadf5b4e11c45`; reused retained checkout,
branch `workplan/aircx-r-native-20261216`. Only original-authority pins and this
plan are added. No candidate function/import/probe/package/numerical execution.
All17 R cards remain NIM; catalog117/native62 stay unchanged. Root's subsequent
VPACC metadata/schema correction and fresh report scope remain separate work.

## API and exact output

Propose `oba_run_aircx(condition_id, frame, aircx_binding, parameters = NULL)`:
the exact ten-field list or exactly `error:{code,path}`. Success keys are
`profileId`, `conditionId`, `groupId`, `equipmentId`, `inputCount`,
`completedRecords`, `observationEligibility`, `pendingState`, `abortedBanks`,
`parameterEvidence`. Preserve every nested member/null, ordered array, integer/
string kind, metric state/reason, IEEE bit and wireHex. No canonical data frame,
raw/confirmed/timeline/fault-duration/SourceSummary projection.

`oba_run_aircx_json` accepts only the existing lexical request fields `frame`,
`parameters`, `aircx_binding`. A configuration-only pair
`oba_validate_aircx_config` and `_json` validates binding then selected
parameters and returns only `identityColumn`, never a fabricated empty run.
Catch only owned internal `oba_aircx_error` into contract envelopes; unrelated
implementation errors remain failures. Missing/NULL parameters mean defaults.

Unknown selector gives `unknown_rule /conditionId`; known unavailable gives
`not_implemented /conditionId`, before forcing any payload/opening files. Check
exact card policy/condition/group pipeline; mismatch gives
`invalid_configuration /card/pipeline`. Read fixed17 installed card paths once
per availability call, not17 repeated catalog scans or a cache. Generic APIs
retain unavailable refusal, then typed `oba_aircx_batch_only` before payloads
once admitted. Other families' signatures/preprocessing stay unchanged. CLI
dispatches complete JSON before CSV/canonical coercion and preserves exclusive
outputs after availability. Configuration-only validation owns any future CSV
configuration-before-transport boundary; no broad CSV claim is implied now.

## Boundary, units and separate collectors

Complete ordered commissioned cohorts retain all members, explicit units and
member equipment/provenance. Nonempty text is NOT VPACC's Unicode-nonblank rule:
no trimming labels/provenance, cohort/member dropping, equipment/proof inference
or invented optional targets. Static checks include unselected optional metadata;
only the selected companion/daily target performs optional arithmetic.

Binding/profile/group/unknown keys precede selected parameters, then whole-table
shape/required columns, all original identity labels, all original clocks, then
current evidence. Preserve escaped-pointer static ordering and earliest original
numeric row. Logical/nonfinite/nonnumeric numeric cells remain unknown evidence,
not zero/one. Nested row values violate scalar shape. Typed classes/NA names must
not invoke S3 conversions; named-list NULL remains present. Input is an explicit
columns/rows table, not implicit data.frame/POSIXct preprocessing.

Convert each canonical member before aggregation: `(C*1.8)+32`, `K*1.8`,
air`Pa/249.08891`, HW`Pa/6894.757293168`. Defaults follow inverse-canonical then
forward-wire exactly like overrides; retain actual round-trip bits/evidence.
Every primitive is binary64 with finite checks and declared-member then
chronological sum order. No sum/mean reassociation, compensation, clipping,
interpolation or later cancellation rescue; short-circuit determines attempts.

Separate AIR startup/old-bank-before-current ordinary completion (900s/10), HW
append-current completion (7200s/20), ECON downstream append-current (1800s/10),
mandatory mixing (1800s/20, exclusive maximum3600s), independent fully-open
stabilization (300s, strictly more than20 post-stabilization samples), and daily
collectors. These defaults do not replace permitted overrides. Positive irregular
links through300s have equal sample weights; longer gaps reset affected banks.
AIR/HW terminal short counts differ from retained ECON short counts. Both sensor
collectors/latches/expiring positive qualifications/repairs run before downstream.
Retain exact companions/components, real aborts/pending banks and scope/reasons.
Tracking is not a suppressing gate; count/span qualification still precedes it.
The operative approvals index resolves the historical pending tracking note.

## Exact calendar and transport

Only complete UTC text or canonical signed decimal microsecond strings, exactly
one per row. No numeric epoch, rounded microticks, rebasing or host Olson/POSIXct.
Validate nonzero submicroseconds before conversion. Compare exact elapsed integer
microticks with the resolved binary64-seconds rational, not rounded duration
quanta/floating epoch subtraction. Keep absolute/elapsed ticks decimal strings.

Pin all598 existing IANA2025b TZif files, not only four fixture zones. Handwrite
R TZif transition/POSIX-footer recurrence and exact Gregorian helpers; no foreign
clock runtime. Split quotient/remainder before exact whole-second conversion;
never convert the full microtick to binary64. Preserve all zone keys/aliases,
historical second offsets and future recurrence. Daily conditions require both
local midnights uniquely round-trip within years0001..9999; ordinary conditions
must not acquire unnecessary daily-bound validation. No86400-second-day shortcut.
Only original next-date observations close dates, before destination evidence;
no EOF midnight/skipped-date fabrication. Retain repeated hours with offsets.

Use family-owned codec/maps/strings and refusal context. Proposed lexical policy
is explicitly witnessed by the existing Rust raw entrypoint: duplicate decoded
keys last wins; strict UTF-8/scalar strings, paired escapes and valid escapedNUL;
deferred number tokens; distinct object/array/null; maximum127 containers including
root/empty; syntax/root-shape refusal `invalid_shape /request`. Python's public
API consumes decoded objects; its external ordinary JSON decoder is not asserted
to share depth/surrogate limits. Source questions below require Root resolution
before uncased parity claims; do not narrow to R-representable strings.

Raw UTF-8 bytes and plain scalar text/exact scalar class-json representation use
nondispatching ingress; reject malformed UTF-8/rawNUL inside the owned decoder.
Other classes cannot coerce metadata/numbers. Owned tagged internals use
nondispatching access even with global S3 hooks. Literal controls/positive hook
reachability must precede helper execution. No borrowed VPACC error/grid policy.

Only pure existing R limb operations on owned validated integers and the qualified
finite exact-decimal formatter are reuse candidates after API/bounds audit.
Do not reuse VPACC clock/grid/classifier/string-blank/error functions. Keep old
function bytes unchanged. New Python-float.hex spelling comes from binary64 bits,
including subnormals/-0, not locale printf. New output writer gets explicit C/comma
JSON/bit proof; no assumption that scientific serialization is locale invariant.

## Native source and staged acceptance

Handwritten idiomatic R modules by API/codec/binding/schedule/parameters/units/
integer-clock/Gregorian/TZif/POSIX/row-admission/evidence/AIR/HW/sensors/ECON/daily/
tracking/output, each<500 lines. No translated Python/Rust kernel, generic numeric
AST, subprocess evaluator, copied PNNL PDF/figure or generated expected output.
Only declarative metadata and licensed timezone data are packaged with notices.

After complete source/control review: actual both-version NIM package generation,
private build/install/custody/lazy/unknown/pipeline/transport/primitives and full
quality. Freeze new independent clock/bit/Unicode/S3/priority controls before
helpers execute. Additional original controls remain distinct from454 histories.
Then separately reviewed physical fixture changes only17 R status/path pairs and
mirrors/provenance, installed79native117catalog, captures full454 output bodies
exclusively/partially and compares original hand/RLE refs with exact keys/kinds/
order/null/binary64/-0/wireHex. Both ordinary full reports derive2296 identities
(1842+454) and corpus anew; no summary-only claim or report restamp. Current and
previous R full lint/tests/check and plain source build required. Stop genuine
mismatch before repair. Root alone admits metadata/integration/global reports.

Future admission must include the exact family R card-schema path/status branch,
`scripts/aircx_metadata.py` native-path validator, wrong-path/other-language
negative controls and REAL all-card validation BEFORE package qualification,
plus packaged mirrors and source manifest as well as17 cards; keep
SQL/Axon/CDL unavailable. Source-only proposal first, not premature activation.
No publication, outreach, timing or commissioned qualification claim.

Source checkpoint amendment: Root approved the shorter configuration-only API names
on 2026-12-17; no aliases or lint exemptions. Root also adopts escaped-pointer
aggregation of identity/schema issues within the static binding category. Existing
ports' combined-invalid corners are being reconciled separately; the original454
scientific expected bodies remain unchanged.
