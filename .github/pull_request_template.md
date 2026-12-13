Describe the rule or feature and link its source witness.

Rule-page definition of done (docs/plans/02-rule-catalog.md):

- [ ] **Plain description**: what the rule detects, in two or three sentences a technician would use.
- [ ] **Why it matters**: the energy, comfort or equipment consequence, with a citation for any number.
- [ ] **Applicability**: equipment types, required sensors, operating states, and when the rule is silent.
- [ ] **Inputs**: roles with units, and what to do when an optional input is missing.
- [ ] **Math**: the governing expression in LaTeX with a symbol table, matching the logic tree.
- [ ] **Diagrams**: (a) the equipment schematic with the rule's sensors and actuators highlighted, (b) the logic diagram, (c) a timing diagram showing raw fault, holdoff and confirmation.
- [ ] **Parameters**: each with unit, default, range, and where the default comes from.
- [ ] **Worked example**: one fault vector walked through numerically, sample by sample.
- [ ] **False positives and limits**: known ways the rule misfires, and tuning advice.
- [ ] **Likely causes and next checks**: what a person should look at when it fires.
- [ ] **Variants**: links to the same idea in other families, with the differences stated.
- [ ] **Provenance**: sources with locators and basis labels; licence note.
- [ ] **Implementations**: status per language; each shown implementation passes conformance.
- [ ] **Vectors**: the minimum set from S5, downloadable.

Repository gates:

- [ ] Scope is one workplan package or rule batch; moves reviewed separately
- [ ] Independent boundary derivation/source review is recorded
- [ ] Lint, types, unit tests, conformance and portal checks pass
- [ ] Matrix regenerated against exact current inputs and implementation sources
- [ ] Educational screening/reference limits remain visible
