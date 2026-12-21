# Ontology classes, equipment shapes and point requirements

Equipment identity is an ontology class. Labels and source aliases help people find
that class; they do not define it. The catalog now pairs physical equipment concepts
with executable SHACL application profiles in
[`equipment-profiles.ttl`](../../spec/ontology/equipment-profiles.ttl).

## Equipment structure

| Equipment | Class authority | Application constraints |
| --- | --- | --- |
| AHU | Brick and S223 AHU | Air inlet/outlet and supply fan |
| Single-zone VAV AHU | S223 G36 `SingleZoneVAVAirHandlingUnit` | AHU structure, variable supply-fan command, exactly one declared HVAC control zone |
| Multi-zone VAV AHU | S223 G36 `MultipleZoneVAVAirHandlingUnit` | AHU structure, variable supply-fan command, at least two declared HVAC control zones |
| Single-duct hydronic AHU | Original local subclass of AHU | One air outlet and water-connected heating/cooling coils |
| Pressure-independent terminal | Original local subclass of S223 single-duct terminal | Explicit pressure-independent flow-control function, airflow observation and setpoint |
| Heat pump | S223 `HeatPump` | Generic heat-pump class; packaging is not inferred |
| Water plants | Original subclasses of S223 `System` | Chiller or cooling-tower membership, respectively |

Other equipment concepts retain their Brick classes and class-specific application
shapes. Spaces and opaque source scopes remain separate from physical equipment.
Every physical equipment concept must name an ontology class and an existing SHACL
shape. Unknown labels, classes, shapes and contradictory hierarchy edges fail builds.

Hydronic construction and zone service are independent dimensions. A hydronic AHU can
also satisfy a single-zone or multi-zone profile. Single-zone and multi-zone profiles
are distinguished by zone count; hydronic equipment is not artificially disjoint
from either.

Zone service is an explicit, complete `equipment-profile:servesZone` application
binding to S223 HVAC `Zone` instances, grounded in `DomainSpace` membership. It is not
inferred from unrestricted airflow reachability, which can traverse return loops.
The physical connections remain represented separately with S223 relations.
SHACL validates the supplied model under this binding contract; it cannot establish
that an incomplete inventory represents every real zone.

## Source authority and scope

The source pin identifies Open223 commit
`79334c8e57b5475717b675035c0cd878b01cd51a` and its complete source-file SHA256.
The checked-in witness contains only 138 class/relation identity and hierarchy facts,
without upstream prose or normative shape bodies. `verify_s223_source` checks those
facts against the exact external source. Brick remains the complete pinned 1.5.0 file.

These original application profiles are a draft screening subset. Passing them does
not establish complete Standard 223 validation or Guideline 36 compliance. The S223
G36 class identities retain their upstream definitions; the local application shapes
do not replace those definitions or infer full class membership from partial data.

## Point identity and collections

The shared point-class filter spans source families. For example, AIRCx supply-air
temperature cohort members and the existing discharge-air-temperature input map to
`brick:Supply_Air_Temperature_Sensor`. Their source names remain wire aliases.
All 17 AIRCx point cohorts now declare member classes and owner context in the draft
role map. The operating-evidence input remains a composite proof contract, with no
fabricated single sensor class or Boolean conversion.

The collection is not a sensor. Its contract retains every commissioned member,
original order, provenance, numeric representation and complete-membership requirement.
The generated `input-requirements.ttl` validates each RDF-list member's point class and
ownership. Nested equipment requirements retain their inverse ownership/part paths.
The class filter finds requirements; it does not assert that a site's supplied points
meet units, scope, operation proof or temporal/evidence requirements.

The original registry, cards, vectors and native numerical implementations are not
renamed. KG1 domain approval and KG1R migration remain pending. Catalog metadata marks
these proposals as drafts and retains unresolved binding gaps.

## Verification

```sh
uv run pytest conformance/tests/test_kb_equipment_profiles.py conformance/tests/test_equipment_discovery.py conformance/tests/test_catalog.py
uv run python -m scripts.validate_kb_roles --check
cd web && npx playwright test equipment-discovery.spec.ts library-catalog.spec.ts
```

Tests include single-/multi-zone cross-rejection, missing structure and wrong medium,
hydronic overlap, complete cohort-member class/ownership checks, nested fan ownership,
source-card preservation, canonical filtering and keyboard/mobile/theme checks.
