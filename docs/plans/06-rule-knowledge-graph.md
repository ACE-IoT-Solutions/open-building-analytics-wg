# 06 — Rule knowledge graph and ontology

Workstream KG. Drafted 2026-12-19. Roadmap: [README.md](README.md).

Today every rule card stands alone. It cites external sources, but nothing in the repository
states, in a form a program can use, that FC2, an APAR rule, an AIRCx check and an Open-FDD rule
all look for the same problem in different ways. Nothing tells a user which rules their points
can support. This workstream defines a small OBA ontology and a knowledge base built on it, so that:

1. rules that detect the same problem are classified as such, together with how they differ;
2. rules, problems, inputs, equipment, methods and sources form a graph that the portal can
   navigate and expand;
3. a user can declare the points they have, by Brick class, and see which rules apply, which
   nearly apply, and, where several rules detect the same problem, compare the sources and
   choose the one that fits their goals.

This connects OBA's executable catalog and conformance records to existing semantic modeling
work. BuildingMOTIF, Mortar and fault ontologies such as FSBrick are prior art; see
[the review](../kb/prior-art.md) for reuse and scope boundaries.

## Progress — 2026-12-20

KG0 is documented and owner decisions are recorded in the roadmap. KG1 now has the full
hash-verified Brick 1.5.0 release, explicit deprecation inventory, typed draft mappings for
all 169 inputs: 53 point-class proposals, 71 source-defined signals and 45 other inputs.
The extension has 14 point classes, two equipment classes and five numeric properties. `make kb-roles` validates these
offline and runs through `make cards` in CI. The 169-role inventory identifies 146 roles in use. Three flow-binding variants remain
explicitly unresolved. See the [draft coverage](../kb/mapping-coverage.md).
**KG1 remains incomplete:** 71 source-defined signals need reviewed matching strategies,
three flow alternatives need distinct bindings, and all mappings need domain approval.
No role migration has started. The equipment-discovery slice now consumes canonical
concepts in the portal; KG2–KG12 remain otherwise incomplete.
See [equipment discovery](../kb/equipment-discovery.md) for its separate navigation-only contract.
See [the foundation guide](../kb/README.md) and [pilot review](../kb/role-map-review.md).

## Starting point (measured 2026-12-19)

| Asset | State | Gap |
|---|---|---|
| `spec/roles/oba-roles.json` | 169 roles; s223, Haystack and Brick fields on each | Only 9 roles name a Brick class; family-prefixed duplicates (for example, zone air temperature appears as `zone_air_temperature`, `zone-comfort-zone_air_temperature`, `schedule_runtime_zone_air_temperature` and `terminal_setback_zone_air_temperature`) |
| `spec/ontologies/` | Pinned term slices: Brick 1.5.0 (11 terms), QUDT, Haystack | A slice is enough to check term existence but not to import a site model |
| `rules/crosswalk.yaml` | 35 "fault ideas", 19 with more than one card | Differences are prose; it covers few cards; no relation types |
| `rules/ocl-crosswalk.yaml` | open-control-library code to card links | Same "related physical idea" relation only |
| Card `category` | control 62, performance 56, schedule 5, sensor 4 | One coarse axis; problem and method are mixed together |
| Card `variants`, `applicability`, `roles.required/optional` | Present on all 127 cards | Not linked to equipment classes or point classes |
| `docs/legacy/FAULT_ROLLUP_GUIDE.md`, `WATER_AIR_FAULT_INTERCONNECTIONS.md` | 2023 symptom-to-cause notes | Unreviewed; useful seed for cause links |

## Design decisions

- **KD1. Authored as typed data, compiled to RDF.** Concepts and relations are authored in
  JSON/YAML, as cards are, and validated by JSON Schema. A build step emits Turtle, JSON-LD and the
  portal's JSON. Generated RDF is never edited by hand.
- **KD2. Reuse before inventing; extend Brick the Brick way.** Brick for point and equipment
  classes, QUDT for units, SKOS for the problem taxonomy, DCTERMS/PROV for sources, SHACL for
  input requirements. The `oawg:` namespace has two modules with different purposes:
  - **`oawg` Brick extension:** point and equipment classes Brick lacks. Each is a subclass of
    the closest Brick class, authored the way Brick authors its own classes (naming, parent,
    tag set, definition, quantity and substance) so it can be proposed upstream unchanged.
  - **`oawg` rule model:** rule, fault concept, method and the relations below. These are
    OAWG-specific and not intended for Brick.
- **KD3. Three layers, kept separate.**
  - *Observes*: the inputs a rule reads.
  - *Detects*: the fault concept it claims evidence for.
  - *Decides*: the method and timing.

  Two rules that share a concept but differ in inputs or method are alternatives, and the
  classification records which layer differs.
- **KD4. Roles are Brick classes.** Every point input (KD8) is defined by exactly one Brick
  class, or an `oawg` extension class when Brick has none. The role's name is derived from that
  class by a fixed rule (KG1), and family-prefixed duplicates collapse into one role. This
  replaces roadmap decision D4: the Open-FDD vocabulary becomes an alias table used at the
  Open-FDD oracle boundary, not our naming base. Renaming is a planned, scripted migration
  (KG1R), not an incidental edit.
- **KD5. A point class alone is not enough.** Applicability is computed per equipment instance: a
  `Supply_Air_Temperature_Sensor` counts only as a point of the right AHU, VAV or FCU.
  Requirements are expressed as Brick class plus equipment relation, as SHACL shapes.
- **KD6. Equivalence is a reviewed claim.** Sharing a concept is derived automatically. "Same
  result within tolerance" requires differential vectors and review, using the card review states
  (draft, reviewed, verified).
- **KD7. No hidden ranking.** Goal presets are transparent sort and filter rules over factual
  attributes (source type, input count, confirmation time, review and conformance state). The UI
  shows why each rule is listed where it is.
- **KD8. Not every input is a point.** Each required role is classified as a *measured point*,
  *command*, *setpoint*, *status*, *configuration value* (for example, design flow), *derived
  value* (computed from other roles) or *parameter*. Only the first four are matched against a
  site's points. The others need a declared value or a derivation.
  The current **unreviewed KG1 draft** additionally distinguishes *supplied observations*
  (including provider/opaque values) and *observation collections* with complete declared
  membership. Both require explicit source bindings and are not automatically matched as
  individual points. This refinement is part of the role-map domain review.
- **KD9. Process guardrails.** These follow from the 2026-12-19 progress report. No new evidence
  packet formats: ordinary lint, schema, unit tests and applicability vectors only. Each package
  has a size and stops for review when it exceeds it. The vertical slice (KG5) must ship before
  catalog-wide classification.

## Core model

| Class | Meaning | Reused from |
|---|---|---|
| `oawg:Rule` | One card (or a catalogued uncarded rule, KG6) | — |
| `oawg:FaultConcept` | A problem a rule can give evidence of: a symptom, such as "MAT outside possible mixing range" | `skos:Concept` |
| `oawg:CauseConcept` | A root cause that symptoms may indicate, such as "OA damper stuck" | `skos:Concept` |
| `oawg:Method` | How a decision is made (table below) | `skos:Concept` |
| Point classes | A rule input is a Brick point class, or an `oawg` extension subclass of one; quantity kind, unit and Haystack tags attached | Brick, QUDT |
| `oawg:InputRequirement` | A rule's need for a point class on an equipment class: required, optional or any-of | SHACL shape |
| `oawg:Source` | Guideline, report, codebase or dataset, pinned | DCTERMS, PROV |
| Equipment classes | AHU, VAV, FCU, chiller, pump and so on | Brick equipment classes |

Rule-to-rule relations (directional; the inverse is generated):

| Relation | Meaning | How established |
|---|---|---|
| `oawg:variantOf` | Same logic, different source defaults or parameters (FC1 vs `openfdd.fc1`) | Existing card `variants`; reviewed |
| `oawg:alternativeTo` | Same fault concept, different inputs or method | Derived from shared `detects` |
| `oawg:specializes` | Fires on a subset of the conditions or states of another | Reviewed claim |
| `oawg:equivalentWithin` | Same verdicts on shared differential vectors within stated tolerance | Differential vectors + review |
| `oawg:prerequisite` | Its result gates another (sensor validity before economizer logic) | Reviewed claim |
| `oawg:corroborates` | Different concept, but evidence for the same cause | Via shared `mayIndicate` cause |

Concept relations: `skos:broader`/`narrower` (taxonomy), `oawg:mayIndicate` (symptom to cause),
`oawg:subsystem` (supply fan and duct, mixing and economizer, cooling coil, heating coil,
terminal and zone, chilled water, hot water, condenser water, unitary, metering) and
`oawg:faultClass` (sensor, actuator or mechanical, control sequence, operation or schedule,
performance degradation).

Method vocabulary (first draft, revised in KG2): limit check; physical-bound or balance check
(mixing, energy, mass); setpoint tracking error; command versus response; persistence or
flatline; oscillation or hunting count; schedule or occupancy conflict; statistical change
detection (CUSUM); KPI threshold (delta-T, efficiency); cross-sensor consistency. Timing is a
separate axis: instantaneous, trailing mean, persistence confirmation, accumulated hours,
daily or cohort statistic.

Attributes that differ between alternatives are structured fields, not prose: inputs added or
removed, threshold and default differences with units, timing, gating, output form (flag, hours,
score) and source authority.

## Packages

| # | Package | Depends on | Size | Milestone |
|---|---|---|---|---|
| KG0 | Prior art, scope and owner decisions | — | S | K0 |
| KG1 | Roles as Brick classes; `oawg` Brick extension | KG0 | L | K0 |
| KGED | Equipment-discovery portal slice | KG0, pinned Brick | M | K0 navigation |
| KG1R | Role migration across cards, vectors and six languages | KG1 | L | K0 pilot, K1 rest |
| KG2 | `oawg` rule-model ontology and SHACL | KG0 | M | K1 |
| KG3 | Concept, cause and method taxonomy | KG2 | M | K1 slice, K2 full |
| KG4 | Card classification fields | KG2, KG3 | M | K1 slice, K2 full |
| KG5 | Vertical slice: mixing and economizer | KG1R pilot, KG2–KG4 slice | M | K1 |
| KG6 | Catalogued uncarded rules | KG4 | M | K2 |
| KG7 | Applicability engine (Rust, Python) | KG1, KG2 | L | K1 core, K3 import |
| KG8 | Portal: point selector and comparison | KG5, KG7 | L | K1 |
| KG9 | Portal: graph explorer | KG5 | M | K2 |
| KG10 | Differential comparison bench | KG4, KG7 | M | K2 |
| KG11 | Site model import (Brick, Haystack) | KG7 | M | K3 |
| KG12 | Publication and upstream proposals | KG2–KG6 | S | K3 |

Milestones:
- **K0:** decisions, Brick role map and the pilot migration.
- **K1:** one subsystem end to end, live in the portal.
- **K2:** the whole catalog classified, plus the graph explorer.
- **K3:** site model import and publication.

## KG0 — Prior art, scope and owner decisions

Goal: avoid rebuilding something that exists, and fix the decisions everything else depends on.

- [x] `docs/kb/prior-art.md`: short notes, each with a pinned link:
  - NREL BuildingMOTIF (SHACL templates checking a model against application needs);
  - Mortar (Brick-query app portability);
  - Brick's own application and query examples;
  - ASHRAE 223 relationship to Brick;
  - published FDD or fault ontologies.

  For each, state what we reuse, what we don't, and why.
- [x] `docs/kb/scope.md`: in scope (classification, applicability, comparison); out of scope
      (root-cause ranking, alarm routing, automatic rule tuning).
- [x] Record owner decisions in [README.md](README.md) (list at the end of this file).

Acceptance: a reviewer can say in one paragraph why OBA's model is not an existing one and which
external vocabularies it imports.

## KG1 — Roles as Brick classes; `oawg` Brick extension

Goal: every point role is defined by one Brick class or one `oawg` extension class, with a
derived name, and every non-point input is classified (KD8).

- [x] Replace the Brick 1.5.0 slice with a full pinned Brick release under `spec/ontologies/`
      (version per KG0 decision) and update `lock.json`. Record classes deprecated in that release
      (for example, the Discharge-to-Supply air renames) so no role lands on a deprecated class.
- [x] Confirm, from the pinned Brick source, how Brick defines a class: naming, parent, tags,
      definition, quantity and substance, and SHACL constraints. Write the convention our extension
      follows into `spec/ontology/README.md`.
- [ ] Mapping table `spec/ontology/role-map.yaml`, one row per current role:
  - current name; Brick class, or proposed `oawg` class with parent;
  - equipment relation (for example, point of AHU, point of upstream AHU);
  - input kind (KD8), QUDT quantity kind and unit, Haystack tag set, s223 property where
    grounded;
  - new role name (rule below); Open-FDD upstream name as an alias.
- [x] Naming rule (owner confirmed in KG0): the role name is the snake_case Brick or `oawg`
      local name. An equipment-scope prefix is added only when one rule needs the same class from
      two equipment, for example `ahu__supply_air_temperature_sensor` on a VAV rule. Names must be
      valid identifiers in Python, Rust, SQL, R and Axon. When two inputs of one rule share class
      and equipment, that is a sign Brick needs a more specific class: define it in `oawg`.
- [ ] `spec/ontology/oawg-brick-ext.ttl`: generated from the extension rows of the map. Every
      class has a Brick parent, a definition in original prose, tags, and a `brick-gap` note
      explaining why existing Brick classes don't fit. It validates when loaded together with
      Brick.
- [ ] Non-point inputs (configuration values, derived values, parameters) are not forced into
      point classes. Configuration values use Brick entity properties if the pinned release has a
      fitting one, otherwise an `oawg` property. Derived values (for example, a G36 operating
      state computed from commands) record their derivation from point roles.
- [ ] Validator `scripts/validate_roles.py` (extended):
  - every role resolves to a Brick or `oawg` class that exists and is not deprecated;
  - every `oawg` class has a Brick ancestor;
  - every name follows the naming rule;
  - no two roles share a class and equipment relation.

Acceptance: 100% of roles used by any card are in the map. Point roles resolve to Brick or
`oawg`. The count of distinct roles after collapse is reported against today's 169. A domain
reviewer signs off the map before KG1R starts, and the `oawg` extension file loads and validates
with the pinned Brick.

Risks: Brick's command, setpoint and status coverage is uneven, and equipment context (which coil,
which fan) matters more than class names. This package carries the most domain judgement; budget
review time for it.

## KGED — Ontology-based equipment and point discovery

Owner-requested first portal use of the KG, independent of point-role migration.
Brick/S223 equipment classes and original SHACL application profiles cover physical
equipment scopes. Shared Brick point requirements include all 17 AIRCx point cohorts.
The library filters canonical IDs and preserves source cards. JSON/RDF exports carry
provenance. Acceptance includes structural cross-rejection, cohort-member ownership,
alias/hierarchy isolation, keyboard/mobile use and no inferred point eligibility.
This does not approve KG1 mappings, migrate roles or complete KG7/KG8 applicability.
Implemented and locally verified; see the [verification report](../reports/2026-12-21-equipment-discovery.md).
See [equipment and input profiles](../kb/equipment-profiles.md) for the subsequent SHACL slice.

## KG1R — Role migration

Goal: rename roles everywhere to the KG1 names in one behaviour-free migration per family, with
conformance re-established on the new names.

Scale (measured 2026-12-19, excluding `docs/evidence` and `docs/reports`): one common role,
`supply_fan_operating_status`, appears in 8,586 tracked files and `mixed_air_temperature` in
3,733. Most are vector CSVs and their copies under `web/public`. This cannot be done by hand.

- [ ] `spec/roles/rename-map.json` generated from `role-map.yaml` (old name to new name).
- [ ] `scripts/migrate_roles.py`:
  - rewrites card `roles`, vector CSV headers and `case.json` bindings;
  - rewrites implementation identifiers in Python, Rust, SQL, R, Axon and CDL graphs, using each
    language's structure (for example, column lists, struct fields, Xeto slots) rather than blind
    text replacement;
  - rewrites portal sources.

  Generated copies (`web/public`, `web/src/data/generated`) are rebuilt by the existing
  build, not edited. Values in vectors and expected results must be byte-identical apart from
  names; the script verifies that.
- [ ] Open-FDD oracle and import adapters translate upstream names through the alias column, so
      the differential oracle keeps working against the pinned upstream.
- [ ] One rename-only PR per family (CLAUDE.md: moves separate from behaviour changes). Each PR
      reruns the family's conformance in every implemented language and regenerates the matrix.
      A family is not merged with stale or missing cells that were verified before.
- [ ] Pilot: `g36.mzvav`, the only family verified in all six languages. Record the actual
      effort in `docs/kb/migration-pilot.md` and stop for review before the remaining families.
- [ ] Bump `spec/VERSION` (breaking) and note the rename in `spec/CHANGELOG.md`. If any package
      has been published by then, keep old names as deprecated aliases for one minor version.

Acceptance: after the last family, no old role name remains outside the alias table and preserved
historical evidence. The matrix shows the same verified cells as before migration, now current
on the new names.

Risks: the previous recovery showed how quickly stale evidence piles up. Migrate one family at a
time, each to a green matrix, and never start a second family while one is half-migrated.

## KG2 — `oawg` rule-model ontology and SHACL

- [ ] `spec/ontology/oawg-rules.ttl` (authored, small): classes and relations from the core
      model, with `rdfs:comment` definitions; imports `oawg-brick-ext.ttl`, the pinned Brick, QUDT
      and SKOS. It stays separate from the Brick extension so the extension can go upstream on
      its own.
- [ ] `spec/schemas/concept.schema.json`, `relation.schema.json`; extend the card schema
      (bump `specVersion`, note it in `spec/CHANGELOG.md`).
- [ ] `scripts/build_kb.py` compiles cards, the role map, concepts and relations to
      `web/public/kb/oba-kb.ttl`, `oba-kb.jsonld` and `web/src/data/generated/kb.json`.
- [ ] SHACL shapes `spec/ontology/shapes.ttl` that validate the compiled graph. Every rule:
  - detects at least one concept;
  - has a method and timing;
  - every reviewed relation has a reviewer and date.
- [ ] Python tests: `pyshacl` validation of the compiled graph; round-trip JSON to RDF to JSON.

Acceptance: `make kb` builds and validates in CI. The TBox is readable on one page, and every
term has a definition.

## KG3 — Concept, cause and method taxonomy

- [ ] `rules/concepts/<subsystem>.yaml`: fault concepts with definition (original prose),
      broader/narrower, subsystem, fault class, and `mayIndicate` causes.
- [ ] `rules/causes.yaml`: cause concepts. Seed from `docs/legacy/FAULT_ROLLUP_GUIDE.md` and
      `WATER_AIR_FAULT_INTERCONNECTIONS.md` after review; mark unreviewed links `draft`.
- [ ] `spec/ontology/methods.yaml`: method and timing vocabularies with definitions and one
      worked example card each.
- [ ] Migrate the 35 groups in `rules/crosswalk.yaml` into concepts. Keep the file as a generated
      view, or delete it once the portal reads the KB (decide in KG5).

Acceptance (slice): mixing and economizer subtree complete. Acceptance (full): every concept is
used by at least one rule, and no rule is filed under a non-leaf concept without a stated reason.

## KG4 — Card classification fields

- [ ] Add to every card:
  - `detects` (concept ids), `method`, `timing`;
  - per-role `requirement` (required, optional, anyOf group);
  - `relations` (typed, with review state);
  - structured `differences` for each `variantOf` and `alternativeTo` (fields from the core
    model).
- [ ] Convert prose differences in `rules/crosswalk.yaml` and `rules/ocl-crosswalk.yaml` to
      structured differences. Keep prose as `note`.
- [ ] Retire the single `category` field into derived values (fault class plus method), keeping
      it as a generated field until the portal stops reading it.
- [ ] `scripts/validate_cards.py` enforces the new fields for `reviewed` cards. Drafts get
      warnings.

Acceptance: slice cards complete in K1; all 127 cards classified in K2.

## KG5 — Vertical slice: mixing and economizer

Mixing and economizer is the area with the most independent sources: G36 FC2/FC3/FC5–FC7, APAR,
AIRCx economizer checks, Open-FDD economizer rules, open-control-library and, as catalogued
entries, Title 24 JA6.3 and IECC economizer faults. It is the best demonstration of "same problem,
different standard".

- [ ] Concepts, causes and method entries for the subsystem (KG3).
- [ ] Classify the existing cards in the subsystem (KG4); list them in `docs/kb/slice-k1.md`.
- [ ] Every input in the slice mapped in KG1 and migrated in the KG1R pilot (FC2–FC7 are in `g36.mzvav`).
- [ ] Hand-written applicability vectors (KG7) for three equipment configurations:
  - a minimal AHU (OAT, MAT, damper command);
  - a typical G36 AHU;
  - an AHU with airflow measurement.

Acceptance: KG7 and KG8 run on this slice, and the portal answers "I have these AHU points: what
can I run, and which economizer check should I pick?" correctly against the vectors.

## KG6 — Catalogued uncarded rules

Goal: the graph shows the landscape even before a full card exists, while keeping that status
clearly distinct.

- [ ] `rules/catalogued/<source>.yaml`: minimal entries with:
  - pinned source locator;
  - detected concept(s);
  - inputs as roles from the KG1 map;
  - method and timing;
  - status `catalogued` (no implementation, no vectors).

  Start with the 45 Open-FDD rules without cards, then Title 24 / IECC economizer faults, G36
  addenda not yet carded, and open-control-library codes that map to no card.
- [ ] Promoting an entry to a card follows [02-rule-catalog.md](02-rule-catalog.md). The entry
      id is reserved, so links survive.

Acceptance: every upstream Open-FDD id appears as a card or a catalogued entry. The portal marks
catalogued entries visibly, and they never appear as runnable.

## KG7 — Applicability engine

Goal: given equipment and available points, return runnable, partially satisfied and inapplicable
rules per equipment instance, with reasons.

- [ ] Input model: a list of equipment instances, each with a Brick equipment class and the Brick or
      `oawg` point classes present (a subclass satisfies a requirement for its parent), plus declared configuration values. This is the
      checklist model; KG11 adds model import.
- [ ] Output: per equipment instance and rule, one of:
  - `runnable`, with the bound role to point mapping;
  - `missing`, listing the absent point classes and anyOf alternatives;
  - `needs-config`, listing the configuration values to declare;
  - `not-applicable`, with a reason (for example, wrong equipment class).
- [ ] "Unlock" summary: for each missing point class, the number of rules it would make runnable.
- [ ] Rust implementation in `packages/rust/oba-kb` (exposed through `oba-wasm`) and Python in
      `packages/python` (`oba.kb.applicable(...)`). Both are native, not one wrapping the other,
      consistent with D6.
- [ ] Applicability vectors `spec/ontology/applicability-vectors/<case>/{site.json,expected.json}`,
      expected values hand-derived. Both implementations must pass all of them.
- [ ] Export the selection as a run configuration (rules plus role bindings) that the Python CLI
      and `oba-cli` accept directly.

Acceptance: Rust and Python agree on every applicability vector. The exported configuration runs
the selected rules on a sample CSV with no manual mapping.

## KG8 — Portal: point selector and comparison

- [ ] `#select` route: choose equipment templates (AHU, VAV, FCU, CHW plant, HW plant and so on),
      then tick the points present. Each point shows its Brick class, Haystack tags and a
      plain-language label. Presets cover common configurations. The state lives in the URL hash
      and local storage only, with no upload.
- [ ] Results grouped by subsystem and fault concept: runnable rules; nearly runnable ("add X to
      unlock N rules"); configuration still needed.
- [ ] Per-concept comparison table for alternatives:
  - source and authority type;
  - inputs and timing;
  - default thresholds with units;
  - output form;
  - review and conformance state;
  - structured differences.
- [ ] Goal presets as transparent sorts (KD7):
  - "guideline-aligned" (G36 first);
  - "fewest points";
  - "fastest confirmation";
  - "most verified implementations";
  - "conservative" (longest confirmation, explicit gating).

  Each preset shows its sort keys.
- [ ] "Use these" builds the KG7 run configuration download and links to each rule page.
- [ ] Rule pages gain a "Same problem, other sources" panel and a "What you need" panel driven by
      the KB.
- [ ] Applicability runs in the WASM worker (KG7 Rust), consistent with `boundary:check`.

Acceptance: Playwright tests drive the three slice configurations and match the applicability
vectors. Keyboard-only use works. A first-time user (domain reviewer) can choose an economizer
check and say why in under five minutes, recorded in `docs/kb/usability-k1.md`.

## KG9 — Portal: graph explorer

- [ ] `#graph` route: start from any node (concept, rule, point class, equipment, source, method)
      and expand neighbours on demand. Filter by node and relation type, and highlight runnable
      rules from the current KG8 selection.
- [ ] Choose a renderer in KG0, judged on bundle size, accessibility and layout stability.
      Candidates: a graph library or a hand-built SVG layout.
- [ ] Every graph view has an equivalent accessible list and table view, and a stable URL.

Acceptance: from FC2, a user reaches all alternatives, their sources, their inputs and the
equipment class in three expansions or fewer. The table view exposes the same facts.

## KG10 — Differential comparison bench

Goal: show, rather than describe, how alternatives disagree.

- [ ] For each concept with two or more implemented rules, a few shared scenario vectors expressed
      in the KG1 roles. Adapters bind each scenario to each rule's roles through KG1.
- [ ] Run all alternatives through the existing native implementations. Report agreement and
      disagreement per scenario in `conformance/` and on the concept page.
- [ ] `equivalentWithin` claims are made only from these results plus review.

Acceptance: for the economizer subsystem, the concept page shows at least one scenario where
alternatives agree and one where they differ, with the structured difference that explains it.

## KG11 — Site model import

- [ ] Brick model (Turtle) import in the worker, using a Rust RDF parser, with matching from KG2
      shapes to equipment instances and bound points. Python equivalent with `rdflib`/`pyshacl`.
- [ ] Haystack import (JSON or Zinc grid of points with tags and equipment refs) mapped through the
      tag sets in the KG1 role map.
- [ ] A plain CSV point list (name, Brick class, equipment) for users without a model.
- [ ] Privacy: everything is parsed locally; nothing leaves the browser.

Acceptance: sample models in `examples/kb/` produce the same applicability results as the
equivalent checklist selections.

## KG12 — Publication and upstream proposals

- [ ] Publish the compiled ontology and KB (Turtle, JSON-LD) at a stable IRI, with versioning
      tied to `spec/VERSION`.
- [ ] `docs/kb/README.md`: how to query the KB, with example SPARQL and Python.
- [ ] Open Brick issues for gaps from `brick-gaps.md` the owner approves. Offer concept and
      crosswalk data to Open-FDD and open-control-library maintainers (owner decision, as in the
      roadmap).

## Risks

- **Classification is judgement.** Concept boundaries will be argued. Mitigation: definitions in
  original prose, review states, and `alternativeTo` derived rather than asserted.
- **False confidence from "runnable".** A rule can be runnable and still wrong for a site (sensor
  placement, sequence differences). The UI repeats the card's limitations and the
  educational-screening disclaimer next to every result.
- **Migration cost and stale evidence.** Renaming touches thousands of files across six
  languages. KG1R limits this with a scripted, behaviour-free migration, one family at a time,
  each ending on a green matrix, and a pilot that stops for review.
- **Brick moves.** Brick classes get added and deprecated between releases. Pin one release,
  check deprecations on every Brick bump, and when an `oawg` class is accepted upstream, make it
  an alias of the new Brick class.
- **Scope creep into a general Brick tool.** Applicability covers OBA rules only; general model
  validation is out of scope.
- **Process cost.** KD9 applies. If KG1 exceeds its size, stop and report rather than adding
  tooling.

## Owner decisions

1. Namespace IRI for `oawg:` (for example, a w3id.org redirect or an ACE-hosted domain).
2. Brick release to pin for full import (current pin is a 1.5.0 slice).
3. Who signs off domain mappings in KG1 and concept definitions in KG3.
4. Graph renderer dependency for KG9.
5. The role naming rule in KG1 (snake_case class name, equipment prefix only when needed).
6. Whether to propose new Brick classes upstream and to share the KB with Open-FDD and
   open-control-library maintainers.
