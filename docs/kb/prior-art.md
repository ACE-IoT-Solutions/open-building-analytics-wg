# Knowledge-graph prior art

Source review: 2026-12-20. These notes establish design inputs, not endorsements or
claims that OBA's classifications have received external review.

OBA combines an equipment/point vocabulary with a catalog of executable screening rules,
their source-specific decisions, and their conformance state. Existing work already covers
semantic application requirements and fault–symptom relationships. Our contribution is the
reviewed connection between those ideas and this multi-source, multi-language rule catalog:
which inputs each alternative needs, how its decisions differ, and what evidence supports it.
We must not claim to have invented fault ontologies or point-based application selection.

## BuildingMOTIF

Pinned witness: [templates at commit 64ae7a0](https://github.com/NatLabRockies/BuildingMOTIF/blob/64ae7a0cb49fdbf9f95fa07ab3592f43800bc40e/docs/explanations/templates.md),
and [shapes and templates at that commit](https://github.com/NatLabRockies/BuildingMOTIF/blob/64ae7a0cb49fdbf9f95fa07ab3592f43800bc40e/docs/explanations/shapes-and-templates.md).
The former NREL repository redirects to NatLabRockies.

Reuse the model of explicit application requirements as SHACL, including equipment relationships
and qualified point requirements. Keep required, optional and alternative requirements distinct.
BuildingMOTIF's template construction and model completion are broader than OBA's checklist.
Do not embed its service or require it to run the browser selector. Compatibility with its
requirements model is a design goal; actual interoperability needs fixtures in KG11.

## Mortar

Pinned publication: Fierro et al., 2018,
[Mortar: An Open Testbed for Portable Building Analytics](https://doi.org/10.1145/3276774.3276796).

Reuse semantic selection and binding so an application can find suitable equipment and points
without hard-coded site names. OBA will expose those bindings in a run configuration.
Mortar's hosted time-series testbed and storage/query infrastructure are outside this project's
scope. OBA's selector must work locally without uploading a site model or time series.

## Brick

Pinned release: [Brick 1.5.0](https://github.com/BrickSchema/Brick/releases/tag/v1.5.0),
[source at 3fdb570](https://github.com/BrickSchema/Brick/tree/3fdb57060a520d333910eb3902eb02ac25c5cf86),
including [examples](https://github.com/BrickSchema/Brick/tree/3fdb57060a520d333910eb3902eb02ac25c5cf86/examples).
The existing ontology lock records the release asset and its SHA-256.

Reuse point/equipment classes, subclass matching, and explicit relationships such as
`hasPoint` and `hasPart`. Class membership alone cannot establish that a point belongs to
the AHU being evaluated. Keep extension proposals separate from rule concepts and methods.
Do not build a general Brick editor or assume a downloaded ontology automatically imports
or validates every site model. Aliases and deprecation are separate facts in the release.

## ASHRAE 223 with Brick

Pinned Brick release witness:
[223 extension at 3fdb570](https://github.com/BrickSchema/Brick/tree/3fdb57060a520d333910eb3902eb02ac25c5cf86/extensions).
Context: [Brick connection modeling](https://docs.brickschema.org/modeling/connections)
and [using 223 with Brick](https://docs.open223.info/brick-rec/).
The documentation URLs are explanatory references, not immutable source pins.

Reuse grounded 223 property/topology information where an existing role supplies it; Brick
adds a point vocabulary to that context. Neither standard replaces the other. Preserve the
pinned Open-FDD property definitions at the oracle boundary. OBA's rule classification is
not an implementation of all 223 topology constraints and does not claim 223 compliance.

## Fault and symptom ontologies

Pinned publication: Hwang, Akinci and Bergés, 2024,
[FSBrick](https://doi.org/10.1017/dce.2024.26).
Pinned implementation: [INFERLab/FSBrick at fe0b3a7](https://github.com/INFERLab/FSBrick/tree/fe0b3a780923a4711971393e67c1054bbe8b3239).

FSBrick extends Brick to represent faults, severity, grouped symptoms and fault–symptom
relationships. Reuse its separation of observed symptoms from inferred faults as a design
input for `detects` versus `mayIndicate`. Evaluate explicit mappings before introducing
overlapping terms in KG2/KG3. No equivalence with FSBrick terms is asserted yet.
Its causal probabilities and adaptive diagnosis are outside this workstream's scope.

Other published semantic FDD work exists, including
[semantic model-based fault detection (2022)](https://www.sciencedirect.com/science/article/abs/pii/S0360132321009410).
That paper is a further-review lead; it is not an adopted vocabulary or evidence source here.

## Vocabulary boundaries

Brick owns point/equipment classes; QUDT owns quantity and unit identifiers; SKOS provides
concept organization; DCTERMS/PROV provide attribution; SHACL expresses requirements.
OBA supplies rule identities, source-specific comparison attributes and reviewed relations
to its conformance-backed implementations. Shared concepts establish alternatives, never
automatic equivalence or a diagnosed root cause. Proposed external alignments remain draft
until their meanings and fixtures have been reviewed.
