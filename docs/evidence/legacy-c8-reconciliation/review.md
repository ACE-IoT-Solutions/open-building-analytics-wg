# C8 legacy reconciliation preparation

This audit pins the 17 modules named by the C8 plan at baseline
`f5bff25f25e214eee58ac2088cfbb82b0399a853`: eight AHU, five VAV and four water-side
rules. The exact original paths, content hashes, function locations, historical
behavior, comparison evidence and per-row blockers are in
[reconciliation.json](reconciliation.json). No legacy code or compatibility wiring
was changed. These are educational reference screening algorithms, not commissioned
controls or verified equipment diagnoses.

## Decisions and their limits

Three entries have a defensible **source-concept supersession** using reviewed
current G36 cards. This means adopting a sourced screen addressing the same
physical idea, with the differences explicitly reviewed. It does not mean the old
and new equations, stations, thresholds or timing are numerically equivalent.
Fourteen entries remain **oba-original candidates**. Their proposed IDs are audit
placeholders, not registered cards or completed definitions. All 17 retirement
statuses are blocked; no independent migration golden corpus has been authored.

The replacement cards were read for their actual expressions, gates, roles,
source locators and implementation declarations. Their exact bytes and source IDs
are pinned in [card-witnesses.json](card-witnesses.json). This audit does not claim
new primary-PDF verification; it relies on those existing reviewed cards and their
recorded public-addendum provenance. Each proposed current replacement has all
seven minimum vector kinds at the baseline. That fact does not demonstrate legacy
behavior parity or make site bindings automatic.

All nine exact card payloads are preserved in [card-witness-payloads](card-witness-payloads),
with paths and hashes in [card-payload-archive.json](card-payload-archive.json).
The checker reads these local historical bytes without Git history, a Git binary
or network access. It additionally compares the six current-baseline witnesses
with their actual checkout bytes. Historical commit IDs remain provenance labels,
not runtime dependencies of the audit.

The [portable verification receipt](portable-verification.json) records a passing
exported checkout with no `.git` directory and no Git executable on `PATH`.
Tampering with one archived historical card makes that same checker fail; the
fixture is then restored. This check does not fetch branches or use network tools.

| Legacy module (original SHA prefix) | C8 disposition | Target or candidate |
|---|---|---|
| [ahu.leaking_cooling_valve](../../../packages/python/src/open_building_analytics/legacy/rules/ahu/leaking_cooling_valve.py) (`fc75302074b6`) | Proposed sourced supersession | [g36.mzvav.fc14](../../../rules/g36.mzvav/fc14/card.yaml) |
| [ahu.leaking_heating_valve](../../../packages/python/src/open_building_analytics/legacy/rules/ahu/leaking_heating_valve.py) (`b8e6d35ae5bd`) | Proposed sourced supersession | [g36.mzvav.fc15](../../../rules/g36.mzvav/fc15/card.yaml) |
| [ahu.mat_sensor_bias](../../../packages/python/src/open_building_analytics/legacy/rules/ahu/mat_sensor_bias.py) (`be71a7c22dec`) | Proposed sourced supersession | [g36.mzvav.fc02](../../../rules/g36.mzvav/fc02/card.yaml), [g36.mzvav.fc03](../../../rules/g36.mzvav/fc03/card.yaml) |
| [ahu.oa_damper_stuck_closed](../../../packages/python/src/open_building_analytics/legacy/rules/ahu/oa_damper_stuck_closed.py) (`0311aae9ccbf`) | Keep candidate; definition/vectors pending | `oba.ahu.outdoor-damper-nonresponse` |
| [ahu.oa_damper_stuck_open](../../../packages/python/src/open_building_analytics/legacy/rules/ahu/oa_damper_stuck_open.py) (`d169e6353dd6`) | Keep candidate; definition/vectors pending | `oba.ahu.outdoor-damper-minimum-mixing` |
| [ahu.clogged_filter](../../../packages/python/src/open_building_analytics/legacy/rules/ahu/clogged_filter.py) (`3247d4340555`) | Keep candidate; definition/vectors pending | `oba.ahu.filter-pressure-drop` |
| [ahu.fan_motor_failure](../../../packages/python/src/open_building_analytics/legacy/rules/ahu/fan_motor_failure.py) (`9ab5db88fac9`) | Keep candidate; definition/vectors pending | `oba.ahu.fan-command-no-airflow` |
| [ahu.fan_belt_slippage](../../../packages/python/src/open_building_analytics/legacy/rules/ahu/fan_belt_slippage.py) (`57ea4b9f5880`) | Keep candidate; definition/vectors pending | `oba.ahu.fan-belt-slippage` |
| [vav.stuck_damper](../../../packages/python/src/open_building_analytics/legacy/rules/vav/stuck_damper.py) (`407c43dfc9ad`) | Keep candidate; definition/vectors pending | `oba.vav.damper-response` |
| [vav.damper_hunting](../../../packages/python/src/open_building_analytics/legacy/rules/vav/damper_hunting.py) (`6bfdb5304cac`) | Keep candidate; definition/vectors pending | `oba.vav.control-oscillation` |
| [vav.leaking_reheat_valve](../../../packages/python/src/open_building_analytics/legacy/rules/vav/leaking_reheat_valve.py) (`11ee4d5dc499`) | Keep candidate; definition/vectors pending | `oba.vav.closed-reheat-temperature-rise` |
| [vav.failed_airflow_sensor](../../../packages/python/src/open_building_analytics/legacy/rules/vav/failed_airflow_sensor.py) (`f2a7678a9d5e`) | Keep candidate; definition/vectors pending | `oba.vav.near-zero-airflow-inconsistency` |
| [vav.zone_temp_sensor_bias](../../../packages/python/src/open_building_analytics/legacy/rules/vav/zone_temp_sensor_bias.py) (`256e61ded129`) | Keep candidate; definition/vectors pending | `oba.vav.satisfied-zone-control-inconsistency` |
| [waterside.cooling_tower_fan_failure](../../../packages/python/src/open_building_analytics/legacy/rules/waterside/cooling_tower_fan_failure.py) (`b6eb904f5a35`) | Keep candidate; definition/vectors pending | `oba.cooling-tower.fan-performance` |
| [waterside.chiller_condenser_fouling](../../../packages/python/src/open_building_analytics/legacy/rules/waterside/chiller_condenser_fouling.py) (`5be2e5d4bece`) | Keep candidate; definition/vectors pending | `oba.chiller.condenser-performance` |
| [waterside.pump_cavitation](../../../packages/python/src/open_building_analytics/legacy/rules/waterside/pump_cavitation.py) (`18170cf6c76c`) | Keep candidate; definition/vectors pending | `oba.pump.cavitation-screen` |
| [waterside.boiler_short_cycling](../../../packages/python/src/open_building_analytics/legacy/rules/waterside/boiler_short_cycling.py) (`a44ba63ae5d3`) | Keep candidate; definition/vectors pending | `oba.boiler.frequent-short-runs` |

The three supersession decisions need these explicit migration choices:

- Cooling and heating valve modules use generic MAT/SAT, fixed historical
  Fahrenheit deltas and retrospective completed-run filtering. FC14/FC15 require
  commissioned coil reference stations, declared thermal/fan paths, source states,
  independent means, uncertainty allowances and elapsed confirmation. The old
  implementation is not a station-binding oracle and cannot be replaced by an
  import rename.
- MAT bias is replaced conceptually by the FC02/FC03 pair, which screens both sides
  of a possible mixing range. The current cards do not require the old damper band
  and include distinct uncertainty, fan-proof and mode-delay rules. Neither the
  legacy expression nor that pair establishes which sensor is biased.

## References that are not current replacements

The planning inventory's names `openfdd.xs-mix`, `openfdd.vav-reheat-leak`,
`openfdd.filter-load`, `openfdd.vav-4`, `openfdd.vav-5`, `openfdd.pid-hunt-1`,
`openfdd.econ-1`, `openfdd.econ-2`, `openfdd.cw-apr-1` and `openfdd.short-cycle`
are comparison leads, not existing card IDs at this baseline. They are not counted
as replacements or silently linked to similarly named algorithms.

The authoritative unmerged Source6 checkpoint is separately pinned at
`1d9cfa3fe51170f227b56858a1a9a37b0a730d4c`. Its `openfdd.vlv-1`, `openfdd.cmd-1`
and `openfdd.dmp-1` cards were read using `git show <commit>:<path>` and remain
explicit **pending references**. VLV-1 has strict SAT versus SP/MAT alternative
branches; CMD-1 is symmetric command/status disagreement without the legacy
no-airflow conjunct; DMP-1 uses closed command and near-OAT temperature rather than
the legacy minimum-mixture residual. None is a numerical equivalent of the
corresponding legacy module. Their historical applicability prose still says no
native implementation while their implementation maps identify Python/Rust kernels.
This observation is resolved in pending Source PR43 at
`d0378a45ed82847310312f591b028aab42672f3f`: the six Source6 limitation fields now
describe Python/Rust/WASM availability and the remaining target gaps. The
[resolution receipt](source6-prose-resolution.json) pins all six before/after card
hashes and records the single-field comparison. That pending fix does not rewrite
the original `1d9` witnesses or make Source6 a legacy-equivalent replacement.

The current `vpacc.reheat-differential` and `vpacc.airflow` cards are also related
screens, not replacements for the legacy threshold classifiers. They require
commissioned calibration, occupied warmup and directional CUSUM. At this baseline
their cards are draft and native evaluators are not admitted. In particular,
CUSUM flow error is not an airflow-sensor-failure diagnosis.

## Remaining work to empty legacy at M5

The table is preparation, not C8 completion. The empty-directory acceptance
requires these reviewable steps:

1. Approve the three source-concept migrations, including a signal/station map,
   applicability changes, timing changes and independent migration examples.
   Explicitly retire the legacy behavior rather than claiming output equivalence.
2. Decide each of the 14 candidate methods: retain a defined `oba-original`
   screen, replace it with a demonstrably matching sourced rule, or retire the
   unsupported diagnostic claim with a documented reason. The detailed per-row
   definition gaps are in the ledger. No equation or published default was
   invented to fill a gap.
3. For retained originals, specify SI roles, finite/missing/optional semantics,
   proof and topology, exact arithmetic, gap/window/EOF and confirmation behavior.
   Review the chiller refrigerant/property relation and pump vapor-pressure/NPSH
   dimensions before any numerical reuse. Review boiler retrospective run lengths
   and assumed cadence explicitly; source titles alone cannot validate them.
4. Author cards, teaching notes and all seven independently derived vector kinds
   before native implementations. Validate source pins and labels; distinguish
   regression tests from independent conformance evidence. Implement each admitted
   language natively and run its required checks before exposing a capability.
5. Inventory and migrate callers of both nested and flat historical APIs. The four
   additional files under `legacy/rules/historical/` are preserved compatibility
   variants, not four extra entries in the planned 17-row count. They differ from
   their nested counterparts; the flat cooling valve uses strict drop and sample
   persistence, for example. Their exact hashes and the compatibility shim are in
   [legacy-source-custody.json](legacy-source-custody.json). Resolve their behavior
   and deprecation separately; do not erase them because the table has 17 rows.
6. Decide the destination of legacy models, CLI and fault hierarchy/rollup code.
   C10/F8 own the separate relationship/suppression and packaging decision. Merely
   deleting the 17 rule files would still leave the legacy directory nonempty.
7. In a later reviewed migration, remove or relocate the covered legacy artifacts,
   preserve their custody archive, verify imports/tests and demonstrate that the
   directory is actually empty. Update the canonical planning inventory and card
   index to the approved supersession/original decisions. Keep moves separate from
   behavior changes in review. This audit authorizes no deletion or publication.

## Claim cleanup and evidence

Six maintained legacy documents were edited. Unsupported financial estimates,
energy-loss/savings percentages, alarm-reduction promises, uncalibrated confidence
percentages and the deployment-readiness label were removed. The old test-report
narrative was replaced with its historical status and evidentiary limits. The main
README contained no matching claim and remains unchanged. No unread bibliography
entry was promoted into a citation to retain a number.

[original-documents.json](original-documents.json) pins all seven original Markdown
files. [legacy-docs-before.zip](legacy-docs-before.zip) preserves their exact bytes
as generated historical evidence, not reviewed teaching content. The retained
functional percentages are individually classified and pinned in
[claims-audit.json](claims-audit.json): synthetic actuator positions and historical
configuration examples, not measured benefits. C10 still must review broader
causal/suppression narratives, and preserved legacy code docstrings are not new
source-qualified claims.

A locked CPython 3.13.14 environment ran the unmodified legacy suite:
`uv run pytest packages/python/tests/legacy -q` produced **98 passed, 1 skipped**.
The skipped test remains a gap; passing legacy tests do not establish physical
correctness or independent goldens. The exact raw log and audit verification are
preserved with this evidence. Ruff, pyrefly and the authored-file length check
cover the new read-only audit checker. Native numerical conformance was not rerun:
no rule kernel, card, vector, dispatcher, capability or status changed.

## Current admission

The original audit and archived card witnesses retain their baseline scope. PR43
merged the six Source screening implementations and corrected their availability
prose at `50632744`. This resolves the historical prose observation; all seventeen
legacy migrations remain blocked by the definition and verification work above.
