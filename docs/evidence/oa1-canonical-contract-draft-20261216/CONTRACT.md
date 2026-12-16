# DRAFT OA-1 exact batch contract

This isolated draft awaits Root review before evaluator work. It adds no public
schema registration, rule card, capability, dispatcher or implementation. The
separate profile is `openfdd-minimum-oa-postgres-16b34032-v1`, exact rule identity
`openfdd.oa-1`. The fixed-six profile remains closed and unchanged. This is
educational reference screening, not commissioned ventilation control or a
ventilation adequacy assessment.

## Request and binding

`schemas/request.schema.json` describes a single equipment, complete batch.
`profileId` and `ruleId` are exact. `binding.equipmentId` is explicit and not
inferred from rows. Every one of the seven roles has an explicit binding record.
The three temperature roles must bind their identity columns in DEG_C. Four
optionals (minimum, fan status, fan command, operating proof) bind their identity
column or explicitly declare `column:null`. Their units are PERCENT for minimum
and source Boolean 0/1 for proof/commands. No automatic scaling, renaming, weather
substitution, feeding-equipment lookup or proof derivation is performed.

Bound columns must exist. Explicit unbound optionals must have no supplied
column and are materialized as NULL only by this named adapter. An all-NULL
bound column stays bound and NULL. Every bound array length equals timestamp
length. Required temperature samples may be NULL; absence of their binding or
column is refused. Inputs are not silently padded, sorted, filled or truncated.
Empty arrays are valid and produce no source group.

`physicalQualification` records mixing-box identity, topology, three actual
measurement stations, own fan evidence and resolved-proof provenance. Synthetic
hand fixtures are expressly tagged; these statements establish their hypothetical
context, not a real site. A site-qualified tag cannot itself establish truth:
site deployment needs separate human evidence review. MAT is not SAT and own
intake OAT is not web weather. Sensor calibration/full mixing and intervening
fan/coil heat remain physical qualification obligations, not inferred facts.

Numeric cells are finite binary64 or JSON null. Boolean, string, object, array,
NaN/Infinity and overflow-to-infinity inputs refuse; no silent missing-value
coercion. Finite underflow and signed zero retain their actual binary64 meaning.
Physical unit labels do not impose new per-cell numeric ranges: source negative
minimum/out-of-range minimum fallbacks and fractional proof thresholds remain
source behavior. Quality flags may be a separate future layer, never a hidden
predicate adjustment. Strict JSON decoding rejects duplicate decoded keys at
every object depth, malformed UTF-8, nonstandard numbers and malformed strings;
raw request bytes and numeric lexemes are retained for provenance.

## Exact time admission

`timestampUtc` contains explicit ISO date/time strings with Z or numeric offset,
valid Gregorian years 0001..9999, seconds 00..59 and at most six fractional
digits. Calendar fields must be valid; offsets are limited to ±14:00, an explicit
narrower canonical domain. Normalize to exact UTC microseconds, require normalized
years in range, then strict increase and uniqueness. Equivalent offset spellings
of one instant are duplicate and refuse. Naive/default index, missing time,
descending time, leap-second spellings and more-than-six fractional digits refuse.
No epoch-unit guess or binary64 timestamp conversion is used.

These restrictions deliberately narrow upstream SQL's accepted input domain.
The original duplicate-clock control remains ambiguous and excluded, not a
deterministic golden. The schema pattern checks only lexical shape; semantic
calendar, offset, length, uniqueness and exact microsecond checks remain required.

## Explicitly separated parameter adapters

`parameterization` selects exactly one adapter. Neither adapter silently accepts
keys from the other's namespace. Parameter defaults are normative in the contract;
JSON Schema's default annotation does not insert values.

`canonical-v1.values` permits these finite numeric values (never Boolean):

| Name | Default | Domain |
|---|---:|---|
| pollSeconds | 300 | >=1, finite |
| confirmationSeconds | 900 | 0..3600 |
| minimumOutdoorAirPercent | 15 | 5..40 |
| minimumMarginPercentPoints | 5 | 0..20 |
| outdoorReturnGuardK | 1.222222 | 0.277778..3.333333 |
| requireRunProof | 1 | 0..1; enabled at >=0.5 |

The canonical adapter's confirmation route is explicitly binary64 seconds /60,
then the original renderer's binary64 minutes *60 and numeric literal formatting.
This route may differ from the starting seconds value. Do not cancel the
operations algebraically or claim arbitrary seconds are identical to a direct
source seconds literal. Binding vectors requiring exact cross-route equivalence
must supply a separately proved witness. Other names map to the corresponding
source tuner without hidden unit conversion; integer/float literal formatting
and PostgreSQL operator resolution are retained.

`source-tuner-v1` instead takes finite numeric `pollSeconds` and an ordered
`overrides` object with original `confirm_min`, `min_oa_frac`,
`oa_min_margin_pct`, `oat_rat_guard`, `require_run_proof` and the legacy
`require_operational_gate`. Defaults and ranges match the pinned renderer.
Decoded object member order is preserved. The old alias is popped and inserted
as the new name only if absent. Thus the new value wins, discarded old values
are not validated, and a surviving old value is appended after remaining keys.
Unknown/retired keys and bad numeric kinds/ranges refuse in original renderer
priority: retired-key scan first, then ordered override scan. Duplicate keys are
refused before this adapter; no last-key-wins behavior is introduced.

The alias property can therefore contain any JSON value when discarded by a
valid new value. If it survives, it must meet the finite numeric 0..1 domain.
The 23 frozen source controls independently witness this precedence and ordering.
The draft schemas describe the accepted set; they do not prescribe diagnostic
ordering or authorize replacing the source-compatible adapter with schema-first
error selection. Poll Boolean is refused here even though the original Python
argument can pass its `math.isfinite` check: another explicit domain restriction.

## Source procedure and exact result

Preserve original per-row source order, fan status priority, global proof skip,
ROWS startup, optional-minimum fallback, strict ratio threshold and separation
guard, forward hold/gap exclusion, and retrospective current-inclusive
confirmation. Fixed600-second startup is translated to ROWS from poll, not an
elapsed-time gate. Source covered time includes accepted intervals even with
startup/off/missing sensor/separation/minimum gates; active can include known
fan-off intervals. Zero fault is not a physical-health assertion.

`schemas/response.schema.json` is exactly:

- `profileId`: the separate exact profile.
- `equipmentId`: the same explicit bound identity.
- `aggregate`: null for no source group, otherwise precisely `equipment_id`,
  `fault_hours`, `covered_hours`, `active_hours`, `fault_pct`.

Aggregate equipment_id must equal outer/bound equipmentId. The four numeric
fields are original PostgreSQL decimal strings (including scale) or null;
JSON numbers are not interchangeable. A global skip has null fault/pct and
literal zero covered/active, distinct from no source group. No raw/confirmed
arrays, status verdict, inferred state, common seconds or plotted time are added.

The exact operation/type/scale review and eight primitive witnesses explain
why binary64 hours or generic rational formatting are insufficient. Future
implementation must prove complete decimal text equivalence across the bound
corpus and broader branch/scale controls. This draft makes no portability claim.

## Admission and corpus boundary

An eventual implementation must check exact own profile/card availability before
payload access, without broadening any fixed-six gate. Error schema/priority,
physical evidence review process and the canonical seconds-route boundary
witnesses need review before implementation. No source-runner exception name is
silently converted into an invented native diagnostic here.

`_generated/source-decimal-oracles` retains all 74 deterministic source cases,
including the two-equipment source group and empty result. Each contains original
raw CSV bytes from the first archived PG probe and a labelled text/null projection.
Those are oracle assets, not 74 claimed singular canonical evaluations. Original
hand rationals and first outputs are untouched. Seven initial canonical fixture
requests structurally bind seven single-equipment original hand inputs. Their
aggregate expected decimals are copied only from the pinned original outputs;
no candidate, source rerun or expected arithmetic generates them. Corpus use is
DRAFT until review, including its physical and narrowed-domain assumptions.
