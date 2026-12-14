# Modelica final-constraint compatibility

The published modelica-json v2.0.0 tool drops parameter `final` qualifiers from
its CXF output. Its actual raw Modelica AST retains `is_final`. The original bare
constraint comparison fails for all 16 models; that result remains in each rule
receipt. The OBA compatibility layer uses only the actual AST and actual emitted
CXF to restore these Boolean flags. It never consults expected cards or graphs to
choose a flag. The expected graph is used afterward for an exact comparison,
including unexpected qualifiers.

All 16 actual card-default models passed published CXF validation, wiring/value/
unit/bounds comparison, exact recovered constraints, and qualifier-preserving
re-export. OpenModelica loaded, checked and translated both original and
re-exported models. `model-preservation.json` shows all 16 original emitted model
files remain byte-identical. These checks do not execute or establish numerical
Modelica fault-pipeline parity.

The explicit `oba-modelica --reexport` path accepts the bounded importer syntax,
not arbitrary Modelica/CXF. Before typed parsing, it rejects duplicate IDs/refs,
partial bindings and malformed metadata. Declared scalar defaults are mandatory;
root assignments must be absent or a complete, exact, finite copy of those
defaults. Integers outside the exact binary64 range are refused. Only redundant
root prefixes/default assignments are removed. The ordinary canonical elaborate
path is unchanged. An explicit standard `S231:isFinal` Boolean is respected by the
writer; contradictory legacy profile locks are rejected.

Pre-authored controls cover removed/added final flags, `final` inside comments
and strings, malformed flags, duplicate declarations, pressure editability,
partial/duplicate/unknown root bindings, changed defaults, large integers and a
one-ULP mismatch. Actual published raw-parser controls pass 6/6; actual re-export
CLI controls pass 10/10. The earlier 8/10 CLI result exposed upstream typed-reader
filling/deduplication and is preserved separately, before the raw JSON guard.
The earlier comparator log preserves the unexpected-final weakness before its
exact-set fix. Intermediate generated artifacts remain in the isolated build
folder; only the final v4 receipt is the final 16-model claim.

Current and Rust 1.85 all-target tests passed 28/28, including 10 metadata/import
checks. Clippy with warnings denied and cargo format passed. Python metadata and
structural tests passed 18/18; selected Python lint/format/type checks passed.
These are the scoped package checks, not a newly executed canonical 1005-case
numerical conformance run. The parent admission run handles that check separately.

`roundtrip.json` and `rules/` retain final rule results plus SHA256 references to
actual raw ASTs, models, compatibility CXF and logs in the isolated build output.
The toolchain/source pins are inherited from `../cdl4-modelica/source-pins.json`.
No published tool or sibling repository was modified.

`linux-provisioning.md` supplies a pinned optional Linux recipe with actually
retrieved amd64/arm64 OCI manifests. Image inspection is not a Linux compatibility
run. Linux provisioning, remote CI execution and Linux 16-model verification
remain explicitly unexecuted. The actual compiler here is the separately pinned
macOS OpenModelica development build.

Root admission independently reran all 1,005 canonical CDL cases, exact full
trace comparison, 2,048 published-CLI graph validations, 80 Python tests and
28 Rust tests. See `root-admission.json` and `root-native.log`.
The executable `scripts/check_modelica_linux.py` and
`.github/workflows/modelica.yml` now provision pinned Linux tools and check all
16 complete rule roundtrips, raw-parser controls and re-export CLI controls.
Their actual Linux execution remains pending; the peer review and fixed
addendum record source review, not runtime acceptance.
