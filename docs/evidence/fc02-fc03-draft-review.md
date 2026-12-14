# Isolated FC02/FC03 authoring receipt

Draft location: `/tmp/oba-fc02-fc03-draft-20261213`, detached base ea654f7.
Nothing from this draft has been copied into the shared working tree or committed.
Current refined schema/validator files were copied into the isolated tree only for validation.

Both cards are revision1/spec0.2.0/status draft, with empty reviewer lists and all six native
implementations explicitly not_implemented. There are52 hand-derived vectors per card, written
before any native predicate. Structural validation is not native conformance or source approval.

## Stable roles and parameters

Required roles are mixed_air_temperature, return_air_temperature,
outdoor_air_temperature_reference, supply_fan_operating_status and
zone_group_mode_last_changed_at. No state/valve/damper inputs or state gate are present.
The first two temperature roles preserve exact pinned upstream meanings, including its Mixed
extension. The outdoor reference is a distinct OBA extension with local/shared binding provenance.
Upstream outdoor_air_intake_temperature remains unchanged and local in scope.

Parameters: mixedAirError3K, returnAirError1K, outdoorAirError1K for local input (explicit3K for
shared); mixedAirSmoothingSeconds, returnAirSmoothingSeconds and outdoorAirSmoothingSeconds300s
independently; confirmationSeconds1800; holdoffSeconds0; maxGapSeconds3600; coverageFloor0;
modeDelaySeconds1800; testModeStartedAt−1; testModeDurationSeconds7200. API ranges are explicit
original validation bounds, not claimed guideline tuning limits.

A binding must document local/shared reference identity, physical location, AHU association,
time alignment and representativeness. Mapping a local upstream intake point is explicit, not
a change to that upstream role. Shared references require the explicit3K setting. The current
numeric rule API cannot itself infer locality or prove that external binding provenance.

## Content coverage against all14 page requirements

| Requirement | Authored evidence | Remaining integration |
|---|---|---|
| Plain description | Card summary and notes introduction | Independent reviewer |
| Why it matters | Card/notes; no invented savings quantities | Independent reviewer |
| Applicability | All-state and MAT-required limitations; no unnecessary classifier | Native pipeline integration |
| Inputs | Five explicit roles/units and no optional fallbacks | Site binding provenance |
| Math | Typed adjusted-min/max tree, LaTeX, six-symbol table | Independent equation review |
| Diagrams | Per-rule original equipment highlight/text data, generated logic graph, worked-vector timing | Add new point anchors to shared AHU renderer |
| Parameters | Defaults, API ranges, units, source and local/shared distinction | Independent source review |
| Worked example | Four rows, explicit predicate/confirmation/interval arithmetic | Native comparison later |
| False positives/limits | Stratification, timestamps, location, reference scope and transient histories | Independent editorial review |
| Causes/next checks | Measurement-first investigation steps | Independent editorial review |
| Variants | Crosswalk and exact pinned-artifact distinction | No external variant card is fabricated |
| Provenance/licence | Exact public locators, source basis, original-prose licence note | No licensed-text compliance claim |
| Implementations | All six honestly absent | Native predicates/reports not authored here |
| Vectors |52literal cases/card, all seven kinds and named boundary/temporal branches | Independent arithmetic review |

The dedicated attributed LBNL dataset illustration remains pending separately. Synthetic inputs are not
represented as published LBNL data, nor are these drafts advertised as completed verified pages.

## Ontology and source checks

Fetched the existing pinned Brick1.5.0 release; its full SHA256 matched the existing lock.
Added only rdf:type/rdfs:label witnesses for Mixed_Air_Temperature_Sensor,
Return_Air_Temperature_Sensor and generic Outside_Air_Temperature_Sensor. The generic outside
class does not encode a shared-to-AHU relationship; that remains explicit binding provenance.
Haystack mixed/return/temp terms were selected from the exact existing52f092f pin. Its outside
marker denotes an intake duct, so the shared reference claims no exact Haystack profile.

Pinned notebook math renders raw-first branch selection, while pinned SQL/Pandas selects adjusted
bounds. Exact source paths, lines, content and SHA256 are recorded in
[the source receipt](fc02-fc03-draft-review.json). Unequal-error vectors target the notebook
interpretation, not a blanket claim that native Open-FDD SQL/Pandas is wrong.

## Checks actually run

The current card validator accepts five cards and all their structural vector metadata/outputs.
The isolated role validator accepts10roles and their pinned ontology witnesses. Rule-index
regeneration produces five authored cards. Markdown links and the500-line gate pass.
Logic graphs were generated from authored logic trees only; no native predicate was written,
no native classifier/rule runner produced any expected values, and no new-rule conformance or
browser execution was claimed. Original native sources and original71fault vectors are untouched.

## Independent agent review and four additional hand cases

On2026-12-13 the sources agent reviewed both equations, parameter/source locators, notes and
all original100 vector expectations. The four pinned Open-FDD source hashes and cited lines
matched; native SQL/Pandas correctly uses adjusted bounds while notebook math differs.
Forty-seven pairs are exact inverse-affine temperature mirrors with identical controls and
expected outputs; the negative-Celsius and unequal-error cases were checked independently.
No equation or temporal-arithmetic defect was found. This is agent review, not human approval,
native verification or completed page acceptance. The existing100 vectors remain byte-identical.

Two additional cases per card were authored before new predicates or timer adapters:
`reference-means-vs-current` distinguishes each reference mean from its current reading at
different rows; `default-test-two-hour-expiry` omits the duration override and places its7200s
expiry inside a7300s held interval. Expected arrays and durations are literal hand derivations.
Independent peer review of these four additions is pending. The JSON receipt records the
current full two-card artifact digest and exact hash algorithm. No shared files were changed.

## Authorized shared integration

On2026-12-13 the parent authorized copying these52-case cards and their scoped role/source
witnesses into workplan/g36-fc02-fc03. The spec agent independently read and recomputed all four
additional source-agent-authored cases: the lagged-reference branch changes and7200s expiry
inside7300s both agree. Those four cases are now peer-reviewed. The previous pending statements
above describe the earlier isolated snapshot. Cards remain draft and all native implementation
claims remain absent until actual verification; the original three cards are byte-identical.

## Native and focused portal integration

The parent authorized reviewed status after the documented independent scopes covered all104
expectations. Python, Rust including compiled WASM, and DuckDB/PostgreSQL each passed all52
cases per card; SQL full-output/timeline parity with Python also passed. The native metadata
is implemented, not verified. Canonical report refresh and global CI remain separate gates.
Four focused production-browser checks passed: both pages render adjusted-bound math, mixing
anchors, linked symbols and logic; both native scrubbers distinguish averaged20 from current
reference10/30. Axe found no serious/critical violations and no page errors occurred. The first
attempt reused a stale4173preview; the successful checks used a fresh private-port production
build. Repository-relative note links are resolved to source-document URLs at build time,
with a focused regression preserving unsafe-link rejection.
