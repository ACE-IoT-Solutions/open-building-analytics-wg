# Isolated Modelica export and roundtrip

The candidate is `/tmp/oba-cdl4-modelica-20261214`, copied from the frozen CDL2 candidate
`0dc4487208026906abd41316838e36296b5091a37fb3739019a7883e27c9277f`.
It adds a bounded Modelica writer, an export CLI and an external verification adapter.
CDL4 full semantic roundtrip remains incomplete: the published tool drops meaningful final
parameter constraints. The strict verifier fails rather than treating those as cosmetic metadata.
It changes no hand-built graph, rule card, canonical vector or CDL numerical implementation.
The Cargo packaging include list adds the writer directory; `default-run` preserves the original
runner after adding the exporter binary. Dependencies remain unchanged.

The implementation adapts the cited `ace-s223-explorer/crates/cdl-modelica` approach, with
MIT attribution retained. It consumes typed documents through published `cdl-model` and
`cdl-cxf` 0.2.0; it does not invent a Modelica command in the published CDL CLI. The standalone
blocks use actual `Buildings.Controls.OBC.CDL.Interfaces` connectors, elementary classes,
units and a Buildings 15.0.0 `uses` annotation. Parameter bounds are preserved.

Sixteen card-default semantic profiles were exported: FC1–FC15 and flatline. For every one,
actual OpenModelica loaded the pinned MSL/Buildings/model files, completed `checkModel` and
`translateModel`, and produced generated compiler artifacts. Actual modelica-json v2.0.0
then produced CXF; the published CDL CLI validated each returned graph. The typed roundtrip
compares instance classes, assignment values, parameter defaults/bounds, connector types,
dimensions/units and every connection. All sixteen pass this structural subset. However, modelica-json v2.0.0 omits final parameter
declaration constraints from returned CXF. `constraint-audit.json` records zero of sixteen full
profile-constraint roundtrips. The verifier now returns failure for that loss; the earlier raw
subset receipts are preserved as historical observations. No numerical Modelica simulation
was performed, so these checks establish translation and structure, not numerical parity.

The Modelica parser changes local document identifiers, ordering and annotations; comparison
ignores presentation-only differences. It does not normalize final constraints away. It normalizes QUDT slash/hash aliases, exact scalar
integer-to-Real coercion and Boolean dimensionless metadata. Real values compare by binary64
bits. Integer values outside the exact structural comparison profile fail closed. Source
percent coordinates remain unchanged numerically and use Modelica dimensionless unit `1`:
99 still means 99 percent, with no implicit conversion to a 0–1 fraction. Original CXF and
source metadata are retained beside the emitted/returned artifacts.

These are compiled profiles, matching the frozen CDL2 parameter contract. FC1 pressureError
remains a real parameter reference in child constants. Parameters already marked as requiring
a profile rebuild become `final parameter` declarations. The CLI does not advertise those
locked parameters as editable controls. Changing smoothing shape, clock period, event/timer
projection or other profile-bound values requires rebuilding the graph and transport from
one validated binding map. The semantic and elaborated source artifacts remain separate.

The exporter reuses the frozen compiler parameter guard before lowering root assignments.
The five CLI controls include accepted pressure rebinding, bounds rejection, clock/shape rebuild
rejection and the existing typed-Real binding requirement. The final guarded binary emits the
same sixteen Modelica byte sequences used by the external compiler/roundtrip checks.

The exporter rejects invalid documents, unsupported classes/declarations, unknown root
bindings and unlowered parameter references. It does not read a fault AST or compute a host
predicate, average, confirmation streak or summary. Existing native CDL graphs retain their
explicit validity, clock/event inputs and bounded runtime profiles. The exported default
profiles do not claim translation of every alternative case-specific ring/window shape.

Actual additional checks: eighteen existing Rust tests, Clippy with warnings denied, twenty-nine
Python CLI/provenance/structure tests (including four structural controls), followed by five
final structural/constraint controls, Ruff and explicit Pyrefly with zero errors. Structural
controls detect changed bounds, constants, classes, connections and one-ULP values; they also
pin the narrowly allowed numeric/Boolean normalization. The original 1,005 CDL golden runs
remain historical evidence in the unchanged CDL2 handoff, not a new execution observation.

Tool/source versions and exact hashes are in `source-pins.json`; the handoff manifest binds
source, generated artifacts and raw logs. The resolved npm dependency lock is retained
as a deterministic gzip artifact.
The modelica-json tag resolves to its exact commit,
while its package.json reports 1.3.1; both identities are recorded rather than conflated.
The verifier is a CI entry point with explicit tool/library paths. `collect_defaults.py`
reproduces all 32 original semantic/execution graph bytes from cards without new expectations.
A proposed dedicated-runner job is in `ci-candidate.yml`; it remains red while final
constraints are lost. Remote CI provisioning
and execution remain pending; no remote job or Modelica numeric conformance is claimed.

The [editor investigation](editor-gap.md) pins the remaining host stylesheet integration gap.
No sibling repository was edited and no maintainer was contacted. Shared admission, final
matrix metadata/reports and owner-held outreach remain separate. The overall workplan goal
is incomplete.
