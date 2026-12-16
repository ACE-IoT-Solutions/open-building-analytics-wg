# OA-1 canonical batch contract proposal

Status: DOCS ONLY, awaiting review. No candidate, card/schema, public dispatch or
capability change. OA-1 remains outside the fixed-six source-screening profile.
This proposal adopts the exact Open-FDD 16b PostgreSQL screening contract, qualified
by the independent hand 86 packet and its first source-only PG 17.12 comparison.
It is educational screening, not commissioned ventilation control or proof of
ventilation adequacy. Canonical admission and transport decisions below remain
separate from original-source arithmetic.

Source basis: [frozen hand review](../evidence/oa1-hand-authority-20261216/SOURCE_REVIEW.md),
[first PostgreSQL evidence](../evidence/oa1-postgresql-oracle-20261216/README.md),
and [distinct renderer API controls](../evidence/oa1-renderer-api-six-20261216/README.md).
All original witnesses resolve to the pinned 16b commit in that packet.

## Existing interfaces inspected

The current Python `source_screening/contracts.py` fixes exactly AHU-DUCTHI,
AHU-SATDEV, AHU-SIMUL, CMD-1, DMP-1 and VLV-1. Its public evaluate_exact checks
native availability and exact card metadata before evaluation; its binding has
equipmentId, identity sourceRoleColumns and resolvedProofProvenance. frame.py
requires explicitly mapped columns, materializes unbound optionals as NULL,
normalizes cell kinds to finite numbers/missing and admits exact microsecond
clocks. The plotting adapter separately refuses unsupported absolute binary64
coordinates after exact evaluation.

Rust `source_screening/config.rs` has a closed six-variant Rule enum and six
literal metadata bindings. `screening_profile.rs` gates exact metadata before
input/configuration; `source_screening/input.rs` and the shared openfdd clock/
numeric/literal codecs cover explicit identity, unique microsecond intervals
and PostgreSQL arithmetic. The existing result contains profileId, raw,
confirmed, common summary and sourceSummary. Source summary uses decimal strings;
its shape varies by these six rules. Only AHU-SATDEV currently uses their startup
ROWS window. These are useful reviewed primitives, not an OA-1 implementation.

Do NOT add a seventh enum member/metadata name, extend the fixed-six schemas,
change its parameter/role allowlists or make unknown IDs fall through to OA-1.
Propose a separately versioned exact namespace, tentatively
`openfdd-minimum-oa-postgres-16b34032-v1`, with eventual exact card identity
`openfdd.oa-1`. Final naming/discriminator needs explicit later schema review.
Its independent corpus and package capability/report scope must stay disjoint.

Potential reuse is limited to reviewed PostgreSQL float8/NUMERIC operations,
confirmation literal conversion and exact UTC-microsecond primitives. Reuse
requires tests against the OA-1 corpus and its own error/priority contract.
Extracting shared code should be reviewed separately from behavioral additions.
The current six-rule scalar normalization must not silently define a new OA-1
raw transport's bad-kind/NaN policy or hide missing bound columns.

## Physical binding and units

One call binds exactly one equipmentId and explicit source-role identities.
Mixed equipment labels refuse; an explicit higher-level batch may split groups
without pooling sensors. Every required role is declared and its column exists:

| Role | Source quantity/unit | Required qualification |
|---|---|---|
| mixed_air_temperature | Celsius | Actual mixed stream of the bound mixing box; not SAT |
| return_air_temperature | Celsius | Return stream feeding that same box |
| outdoor_air_intake_temperature | Celsius | Own intake stream; no weather-service substitution |
| outdoor_air_intake_minimum | percent 0..100 | Optional source minimum, not a 0..1 fraction |
| supply_fan_operating_status | unitless 0/1 or explicit 0..1 source fraction | Own fan status |
| supply_fan_command | unitless 0/1 or explicit 0..1 source fraction | Own fan command fallback |
| operating_status | explicit resolved source proof | Evidence of source-model resolution, not inferred from fan |

Bindings must cite mixing-box topology, measurement stations, source units and
resolved-proof provenance. The three temperature roles are required. Fan status, fan command, operating
status and the bound minimum are optional; absence is declared explicitly, not
inferred from a missing column. Source percent and Boolean role labels describe
physical quantities, not additional numeric admission bounds: finite negative/
out-of-range values have the original fallback/threshold behavior and are covered
by source controls. A site-quality assessment may flag them separately.

Original vocabulary does not prove fully mixed air,
calibration or absence of intervening fan/coil heat. Those need real equipment
qualification evidence before any site use. Unclamped/out-of-envelope handcases
are source arithmetic controls, not asserted physically valid operating points.
No sensor values, units, feeders or eligibility may be inferred from magnitude,
column spelling, ontology proximity or supplied state. There is no automatic
outdoor-weather request or external data receiver.

For an initial simple transport, retain explicit identity source-role labels as
the six-profile binding does. Upstream/BAS renaming and source-unit conversion
must be a separately disclosed adapter with provenance. The new binding must
also disclose physical qualifications; copying only the old three binding keys
would not establish them.

## Missing, absent and null rules

Required missing binding/column is a typed admission refusal. Required present
NULL samples remain source NULL comparisons, producing raw 0 in the SQL procedure.
Optional unbound roles are explicitly declared unbound and materialized as NULL
only by the named adapter. A declared bound role whose column is absent refuses;
a present all-NULL column is preserved. This keeps the five original 42703
missing-column probes separate from source wide-table all-NULL behavior.

No available proof signal is invented. With proof required and no nonNULL
operating_status anywhere, the source skips. With no nonNULL fan status/command
anywhere, it skips even if proof is disabled. One known 0 prevents global
missing-data skip; it does not establish running. A nonNULL status dominates
command, including 0; command fills only NULL status. Thresholds remain strict>.05.
A NULL minimum falls back to default 15 without subtracting margin; bound 0
creates a NULL threshold; positive valid minima use max(minimum-margin,0).

The new transport should explicitly admit finite binary64 numeric cells or NULL,
with a separately reviewed bad-kind/nonfinite policy. Do not inherit the old
frame helper's silent coercion accidentally. Finite inputs can still trigger
PostgreSQL intermediate float8 overflow; preserving its refusal priority needs
additional hand/oracle cases before a full native numeric compatibility claim.

## Clocks, held time and confirmation

Admit explicit timezone-bearing source clocks at exact PostgreSQL microseconds;
normalize to UTC before requiring STRICT increase and uniqueness. Different
lexical offsets that denote one instant are duplicates. Refuse descending,
missing/naive/default-index or duplicate clocks. This is a deliberate canonical
restriction of source-domain ambiguity, not a claim that original SQL rejects
duplicates. The source duplicate control remains excluded from deterministic
goldens. Any integer-microsecond or exact floating-seconds transport needs an
explicit declared representation and the reviewed codec; do not guess epoch
units or round near-injective coordinates. Plotting refusal remains separate.

Preserve the actual OA-1 timing policy: startup is
max(1,ceil(600/pollSeconds)) consecutive fan-on rows, current included; it does not
become an elapsed 600-second gate. Forward holds require positive dt <= 3600 seconds,
exclude the last row's nonexistent hold, and gaps >3600 break confirmation.
They do not reset the earlier ROWS startup window. Confirmation sums the current
accepted hold retrospectively, so the entire interval that reaches the delay
counts. Do not substitute a streaming/left-edge or row-count confirmation.

## Parameters and alias boundary

Proposed canonical names and defaults:

| Canonical name | Original renderer control | Default/range |
|---|---|---|
| pollSeconds | poll_seconds argument |300; finite>=1 |
| confirmationSeconds | confirm_min through explicit seconds->minutes->renderedseconds adapter |900;0..3600 |
| minimumOutdoorAirPercent | min_oa_frac |15;5..40 percent |
| minimumMarginPercentPoints | oa_min_margin_pct |5;0..20 percentage points |
| outdoorReturnGuardK | oat_rat_guard |1.222222;0.277778..3.333333 K |
| requireRunProof | require_run_proof |1; finite0..1, enabled at>=.5 |

Boolean objects are invalid numeric parameters, even for requireRunProof.
Source frontend step sizes are presentation metadata, not extra integer/step
validation. Fixed safeguards remain startup 600seconds and max gap3600seconds.
CONFIRM_ROWS, POLL_SECONDS and minimum-active-coverage floor are not new user
controls for this procedure. Retired startup/coverage overrides remain refused.
Do not reinterpret registry confirm_seconds as a renderer key or minutes.

Keep a strict canonical namespace. If source-tuner compatibility is offered,
make it a separately named input adapter and preserve the ORIGINAL precedence:
`require_operational_gate` aliases `require_run_proof`; when both occur the new
name wins, and the discarded old value is not separately validated. A new invalid
value still fails; an old invalid value can be ignored when valid new is present.
Unknown/retired keys and numeric kind/range failures retain source priority.
Canonical and source-tuner objects must not be silently mixed. The original 86-case source packet does not cover these combinations. A distinct
[pre-frozen 23-control API probe](../evidence/oa1-alias-controls-20261216/README.md)
now verifies the stated ignored-old/new-wins and ordered validation behavior.
The six-control API probe remains separate. No native adapter exists or is
qualified by these source-only observations.

## Exact aggregate output and admission separation

Initial exact evaluation should be a batch Level 1 aggregate API. Its normative
source aggregate is precisely equipment_id, fault_hours, covered_hours,
active_hours and fault_pct. Preserve PostgreSQL NUMERIC decimal values as exact
decimal text/null only after proving the codec against OA operation/type/scale
routes, with independent source string/value attribution. The
[separate numeric review and eight primitive controls](../evidence/oa1-numeric-operations-20261216/README.md)
identify these routes; they do not establish complete decimal-byte portability.
The first 74 detector outputs used rational tolerances, not decimal byte equality. Preserve equipment identity; no-data is no source
group (an explicit outer aggregate:null), while a skipped group has NULL fault,
zero covered/active and NULL pct. Never collapse these to one zero result.

A proposed outer envelope may contain the separate profileId, equipmentId and
that exact aggregate object. Final field naming/schema must be reviewed before
implementation. Do not reuse the fixed-six profileId, invent raw/confirmed
vectors or a health verdict from this aggregate-only oracle. A later common
seconds/status/plot wrapper requires independently reviewed attribution and its
own contract; it must disclose that source covered time includes off/startup/
missing/separation/no-minimum holds and active may include known fan-off time.

Availability/card-binding checks must precede payload access. OA-1 needs its own
closed exact metadata, report membership/source digest and per-language admission;
existing six-rule gates stay closed. Exact API success does not authorize a
lossy plotting representation or broaden canonical/Source15/economizer/SZVAV
scope. Package installation, source-exact SDK and WASM/browser/lifecycle/performance
work remain later phases with fresh actual-artifact proofs. No candidate,
capability or schema change is authorized by this document alone.
