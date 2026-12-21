# Equipment discovery

The library uses canonical discovery concepts instead of treating each card's equipment
spelling as a separate filter option. This is the first portal consumer of the KG
foundation. It does not establish a site's equipment or point bindings.

## Authored model and authority

[`equipment-discovery.json`](../../spec/ontology/equipment-discovery.json) represents
all 21 current source labels with 20 concepts, including a terminal-unit grouping.
The schema is [`equipment-discovery.schema.json`](../../spec/schemas/equipment-discovery.schema.json).
The compiler checks the unchanged, hash-pinned Brick 1.5.0 release offline.

- `ahu` and `air-handling-unit` share `brick:Air_Handling_Unit`. Brick's explicit
  `AHU` and `Air_Handler_Unit` aliases are retained in the semantic search metadata.
- `heatpump` and `heat-pump` share a generic heat-pump concept. An exact packaged
  heat-pump or condensing-unit class is not inferred.
- Multi-zone and single-zone VAV AHUs use the pinned S223 G36 class identities.
  Single-duct hydronic construction remains a separate local subclass. Physical
  classes have executable [SHACL application profiles](equipment-profiles.md).
- Represented Brick subclass relationships are imported, including FCU, VAV and
  baseboard equipment beneath terminal units.
- Equipment, systems/loops, locations and broad source scopes are distinguished.
  `zone_other` remains distinct from a qualified HVAC zone. Plant boundaries remain
  distinct from their individual chillers and cooling towers.

Unknown source labels, duplicate aliases, hierarchy cycles, deprecated/noncanonical
class IDs, point classes and unsupported ontology aliases fail validation. New labels
must be explicitly modeled rather than silently appearing as unrelated options.

## Navigation semantics

A selected concept matches declared card scopes that are equal, broader or narrower.
Sibling scopes do not match each other. Consequently:

| Selection | Discovery result |
| --- | --- |
| Air handling unit (AHU) | 106 generic and specialized AHU cards |
| Single-zone VAV AHU | 63 cards: 14 single-zone cards and 49 generic AHU cards |
| Heat pump | Eight cards spanning both source spellings |

The single-zone selection excludes the multi-zone and APAR-specific scopes. These
results are candidates for inspection, not an assertion that every card applies to
the selected physical equipment. The scope explanation and each card's requirements
remain part of that decision. Text search also searches equipment names and aliases;
it can still find other cards that mention an AHU in their title or role names.

```mermaid
graph TD
  AHU[Air handling unit] --> MZ[Multi-zone VAV scope]
  AHU --> SZ[Single-zone VAV scope]
  AHU --> HY[Single-duct hydronic scope]
  S[Generic AHU cards] -. declared scope .-> AHU
  G[Single-zone cards] -. declared scope .-> SZ
```

## Catalog and RDF contract

Catalog schema 1.1.0 adds:

- `equipmentVocabulary`: preferred labels, kinds, aliases, broader relationships
  and source-map/ontology provenance.
- Per-card `equipmentConceptIds`: directly declared scopes.
- Per-card `equipmentFilterIds`: compatible broader/narrower navigation choices.
- Per-card `equipmentSearchTerms`: labels and explicit aliases.

The original `equipment` array and published rule definitions retain their exact
source values. Roles, values, units, vectors, evaluators and conformance receipts
are not renamed or reinterpreted.

`equipment.json` exports the vocabulary; `equipment.ttl` exports its SKOS hierarchy
and links card documents to their declared concepts with `dcterms:subject`.
This relation describes the document's subject, not qualified site applicability.
The local draft URNs are not an upstream ontology publication or domain sign-off.
S223 class identities and original application profiles now ground equipment scope;
the profiles validate a declared subset, not the complete normative S223 shapes.

The column checklist still compares literal role names. Selecting AHU neither
supplies a missing column nor resolves its equipment association. KG1 review,
KG1R migration, site matching and the graph explorer remain separate work.

## Verification

```sh
uv run pytest conformance/tests/test_equipment_discovery.py conformance/tests/test_catalog.py
uv run python scripts/build_catalog.py
npm --prefix web run types:generate
npm --prefix web run typecheck
npm --prefix web test
cd web && npx playwright test equipment-discovery.spec.ts library-catalog.spec.ts
```

Tests cover explicit equivalence, hierarchy isolation, card-byte preservation,
rejected mappings, generated RDF, complete current-label coverage, input-readiness
boundaries, keyboard operation, responsive layout and both themes.
