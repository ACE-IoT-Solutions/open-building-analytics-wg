# OBA ontology authoring conventions

Status: KG1 foundation, draft mappings. Namespace `urn:oba:ontology:draft:` is temporary;
it is not a published ontology or a promise of persistent external identifiers.
Owner decisions are in [the roadmap](../../docs/plans/README.md#knowledge-graph-decisions).

## Pinned Brick conventions

The source is Brick 1.5.0, commit `3fdb57060a520d333910eb3902eb02ac25c5cf86`.
Its [sensor definitions](https://github.com/BrickSchema/Brick/blob/3fdb57060a520d333910eb3902eb02ac25c5cf86/bricksrc/sensor.py),
[command definitions](https://github.com/BrickSchema/Brick/blob/3fdb57060a520d333910eb3902eb02ac25c5cf86/bricksrc/command.py)
and [root class shapes](https://github.com/BrickSchema/Brick/blob/3fdb57060a520d333910eb3902eb02ac25c5cf86/bricksrc/root_class_shapes.ttl)
are the pinned conventions, rather than a moving documentation site.

Brick's source organizes class definitions under parents, using underscore-separated class
names, tag sets and vocabulary annotations. The built asset exposes `owl:Class`,
`rdfs:subClassOf`, `skos:definition`, `brick:hasAssociatedTag`, `brick:hasQuantity` and
`brick:hasSubstance` statements. Constraints and inference rules are expressed in SHACL.
Quantity/substance annotations are meaningful where the quantity or medium is defined;
statuses do not acquire a fabricated physical quantity.

`brick-extensions.yaml` authors only gaps in point classes, with original definitions,
an existing nondeprecated Brick parent, existing Brick tags, QUDT quantity and Brick
substance, plus a specific `brickGap` explanation. The 14 point-class proposals, two equipment classes and five numeric entity properties are not approved
or submitted upstream. Entity properties describe supplied settings, without creating Point
classes or mandatory telemetry. Their declared units must match the original registry. `oawg-brick-ext.ttl` is generated; never edit it directly.
The separate rule model in KG2 will own methods, concepts and comparison relations.

## Proposed role map

`role-map.yaml` joins the pilot rows and explicitly listed `role-maps/` domain fragments.
All 169 registry inputs have draft rows. There are 53 point-class proposals, 71 source-defined
signals without exact class proposals, and 45 configuration, derived or observation inputs.
Source-defined signals still need reviewed matching strategies. Fragments cannot change
review state. This is not the KG1R migration.
Each row joins the unchanged source registry by `currentName`; canonical unit, quantity kind,
Haystack tags, grounded 223 property and Open-FDD upstream alias come from that row of
`spec/roles/oba-roles.json`. We avoid maintaining contradictory copies of those fields.
An empty upstream alias remains empty; an OBA-specific input does not gain an upstream alias.

Point names are the lowercase underscore-separated local class name. Where two equipment
bindings need distinction, `scopePrefix` supplies `equipment__class_name`. The valve prefixes
separate heating and cooling equipment. `equipmentPath` follows typed relationships starting
at `equipmentClass`; its final entity must own the point through `brick:hasPoint`.
For example, an AHU's supply fan status is on its `brick:Supply_Fan` part, not any fan on site.
A VAV's zone input follows its `brick:feeds` path to `rec:HVACZone`. A direct zone input
instead has `locationClass`, explicitly separate from an `equipmentClass` root. REC spatial
classes are read from the same pinned Brick asset; deprecated location classes are rejected.
These are requirements for future matching; this validator does not infer a real site's topology.

Meaning and representation are independent. `representation` records the registry's
value type, unit and any declared carrier union or allowed values, with a cited source
interpretation. A numeric status stays numeric. If no exact point class is established,
a point-like input may instead retain its source name and declare `semantic` meaning,
source and scope together with its representation. It asserts no Brick class or station.
See [signal semantics](../../docs/kb/domain-map-review.md#signal-meaning-and-representation)
for the fractional operating-duty example and its rule-specific predicates.

Multiple old aliases may collapse to one canonical name with identical class and equipment
requirements. Different canonical names may not describe an identical binding. Non-point inputs
have no `pointClass`: their derivation/configuration must be declared separately. A documented
derivation is not an implemented or automatically available derivation. In particular, the
zone-group timestamp still needs complete histories for all served groups.
Observation collections can declare an `observation.member` point class, equipment owner
and path. This types each member without treating the collection as one sensor. All 17
AIRCx point cohorts have such draft member mappings; complete ordered membership and
commissioning evidence remain required. See [equipment and input profiles](../../docs/kb/equipment-profiles.md).

`sourceBinding` links a requirement to a hash-pinned source-contract record using a JSON
Pointer, source role, source unit and declared conversion where available. The validator
checks that these describe the selected canonical role exactly. This metadata describes
the existing adapter; it performs no conversion. See the
[source-specific review](../../docs/kb/source-map-review.md).

## Commands and limits

```sh
make kb-roles
uv run python -m scripts.validate_kb_roles --write
uv run python -m scripts.validate_kb_roles --check --require-reviewed
```

The last command intentionally fails until the entire map is complete and domain-reviewed.
Routine checks validate the draft schemas, class existence, hierarchy, equipment types, input
kinds, name derivation, duplicate bindings, extension metadata and generated output freshness.
They do not prove semantic equivalence, approve a mapping or claim full Brick SHACL conformance.
SHACL validation of the compiled rule graph belongs to KG2.

[The inventory](../../docs/kb/role-inventory.md) lists every current role and its card usage.
[The deprecation table](../../docs/kb/brick-deprecations.md) records explicit release flags,
without treating aliases as deprecated. [The pilot review](../../docs/kb/role-map-review.md)
shows the proposed bindings in readable form. No live role or vector is renamed by these tools.

## Source observations and unresolved variants

The draft adds two non-point kinds for contracts that the original seven kinds did not
capture accurately. `supplied-observation` retains provider, aggregate utility or opaque
source values. `observation-collection` requires an explicit full commissioned membership.
Both reference their source contract and require explicit binding. Neither gets a Point
class merely from a column name. The added kinds remain subject to domain review.

Equipment extensions retain a nondeprecated Brick equipment parent. Status extensions
have no fabricated physical quantity or substance; sensor and setpoint extensions still
require both. Numeric entity properties carry explicit canonical units.

Known `bindingGaps` block migration even if someone marks the map reviewed. The total-AHU
flow aggregate and single-zone fan-speed estimate still need complete explicit alternatives.
Draft coverage is not proof that every variant is represented or that aliases are equivalent.
