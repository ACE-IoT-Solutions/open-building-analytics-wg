# Canonical role-kind amendment before registration

The original public proposal `52fbddb5` and all229 frozen files remain untouched.
Root found that its proposed new canonical chilled_water_pump_command numeric role
would reuse an upstream Boolean/Binary-OnOff name. The amended canonical ID is
**chilled_water_screening_pump_command**. Exact SQL/sourceRole, JSON column and
binding role key remain chilled_water_pump_command; numeric threshold >0.5 and all
science/expected bodies are unchanged. This is a vocabulary/ontology boundary,
not a new command scale or a kernel change.

`role-kind-audit.json` inspects all nine complete role-kind/unit/range records in
pinned spec/roles/upstream/openfdd-roles.json, SHA-256
45938c32adaaa019bdfe59f7c658985327c80f36be570426a00314a9437977f4.
That local witness labels itself1.1.0-draft.1 / Open-FDD5.0.22; its source ontology
pins remain its own declarations, not a new claim of independent whole-role
ontology verification by this amendment.

Four upstream roles are Boolean: pump command, pump status, chiller status and
resolved operating status. All four now have distinct proposed numeric-screening
canonical IDs. No Boolean role is widened or silently treated as percent. The
other five are numerical temperature/current/power/flow quantities. The new OBA
absolute temperature roles use K explicitly; existing upstream°C definitions stay
unchanged. The declared K→°C, W→kW and m3/s→L/s adapter boundaries remain explicit,
without universal round-trip/aggregate equivalence. Upstream nonnegative current/
flow ranges and ontology equipment scopes are not silently imported as raw SQL
admission or exact ontology mappings. Every proposed whole-role ontology mapping
remains null with a stated qualification rationale.

`roles-amended.json` supersedes only the original proposal's canonical vocabulary
mapping/rationale for future registration. It changes no live role, card, schema,
registry, source input, scientific expected or API binding field. Future diagram
anchors must use the amended canonical command ID, while source columns retain
their exact source names. Old diagram/native proof stays labeled with its actual
mapping/resource scope.

The private development fixture closure must add the amended mapping, this audit/
amendment and pinned upstream role witness; its native authority-index and contract
hashes must change. The exact raw66 source request/expected projections and three
fixture card/manifest/registry postimages need not change: their native wire keys
remain source keys. Record resulting closure deltas separately; old775-resource
index/contract and first results remain preserved as historical source/unit scope.
No prior first science result is relabeled as testing the new canonical role ID.
