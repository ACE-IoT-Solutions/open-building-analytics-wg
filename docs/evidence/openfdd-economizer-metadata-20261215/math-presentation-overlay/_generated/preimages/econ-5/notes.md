# Preheat over-conditioning

This is an original pre-native teaching contract for the pinned Open-FDD SQL profile.
It is not a commissioned control, an implemented evaluator or a healthy-equipment test.

The source comparison is: Heating >1 and the selected preheat rise >1.222222: subtract OAT when OAT>target, or target when OAT<target.

Equal OAT and target make both branches false. The sensor and heating command must be physically qualified to the preheat heat source; generic mixed/supply sensors are not automatic aliases.

Status-first own fan; ceil(600/poll) current-inclusive on-row bank. Resolved operating proof is separate from own-fan evidence. Known status wins
over command; missing proof is never inferred from a point name. Required columns and
nonnull row operands are separate concepts. Literal CASE false can retain covered time
despite missing measurements; those counters describe source screening, not completeness.

The declared poll interval determines a row bank, not synthetic resampling. Actual holds
use exact timestamp differences up to and including 3,600 seconds. A larger gap breaks
confirmation; the last row has no trailing interval. Confirmation includes the current
row's forward hold, so a completed batch labels time retrospectively. There is no G36
mean bank, immediate streaming completion, source five-percent running floor or EOF hold.

Original nullable source summaries keep all four fields and decimal text. Empty history
has no SQL group and therefore sourceSummary:null. The common adapter orders no data,
global missing proof, zero active time, then fault/pass; it uses suppressed held totals
before hours division. A passing source result does not establish physical health.

The literal cases and their RLE truth arrays were authored before the original PostgreSQL
query was replayed. A replay is an independent source oracle, not an expected generator.
Any discrepancy must preserve the old input/expected bytes and identify its source basis.

## Binding and evaluation contract

The normative adopted contract is in [the evidence packet](../../../docs/evidence/openfdd-economizer-metadata-20261215/contract/API-ENTRYPOINT.md). Parameters use SI seconds, Celsius, kelvin differences and percent. confirmationSeconds converts once to source minutes; startup remains the fixed600second source constant. pollSeconds has the explicit OBA bound1..86400. Unknown/retired parameters refuse; current require_run_proof wins its historical alias.

All target paths are null and capabilities remain not_implemented. Original teaching prose and figures use CC BY4.0; upstream source code remains MIT-attributed. Educational reference screening logic is not commissioned controls. Reviewed expectations are immutable; native test results require a separate admission decision.

## Comparison and symbols

The following source comparison is descriptive mathematics, not a numerical AST or a canonical G36 pipeline. The exact SQL branches and evaluation order remain authoritative.

$$c(t)=h(t)>h_{min}\ \land\ \Big[\big(T_{oa}>T_{sp}\land T_{ph}-T_{oa}>\Delta_{over}\big)\ \lor\ \big(T_{oa}<T_{sp}\land T_{ph}-T_{sp}>\Delta_{over}\big)\Big]$$

| Symbol | Meaning |
| --- | --- |
| T_{ph} | preheat coil leaving air temperature, degC |
| T_{sp} | supply air temperature setpoint, degC |
| T_{oa} | outdoor air temperature, degC |
| h | heating valve command, % |
| h_{min} | heating valve open minimum |
| \Delta_{over} | preheat over-temperature |

Optional role bindings that are omitted remain null, even when a same-named extra column exists. Own-fan command and proof remain start/stop values in unit1; actuator commands and minimum outdoor-air settings remain percent. Weather dry bulb and dewpoint are passive qualified web observations, not BAS sensors. ECON-5 needs the complete same-coil assertion before inspecting rows.

## Worked fault vector

The immutable `base-fault` vector has the following original clock coordinates and reviewed labels. Each positive forward delta up to and including 3600 seconds contributes its exact duration. A delta greater than 3600 seconds contributes zero and breaks confirmation; the final row contributes zero. These completed-batch labels are retrospective.

| UTC clock | Held seconds | Raw | Confirmed |
| --- | ---: | --- | --- |
| 2026-01-01T00:00:00.000000Z | 300 | true | true |
| 2026-01-01T00:05:00.000000Z | 300 | true | true |
| 2026-01-01T00:10:00.000000Z | 0 | true | true |

Literal input values, including equipment labels and missing tokens, are in the downloadable CSV. The hand-reviewed common totals are faultSeconds=600, coveredSeconds=600, activeSeconds=600. These counters come from held totals before division into source hours; exact source decimal text is preserved in expected.json.

## Investigation, limits and variants

Check the explicit point and equipment bindings first, then compare actuator commands with field observations and the operating sequence. A source fault identifies a screening condition; it does not locate a failed component. Check passive weather context for ECON-3/6 and both ports of the same preheat coil for ECON-5. Tuning changes a source comparison and should follow an engineering review of the intended operating sequence.

ECON-1 examines a closed damper in favorable measured BAS temperature; ECON-2 examines excessive opening at high measured BAS temperature without an own-fan startup gate. ECON-3 adds mechanical cooling and qualified weather limits. ECON-4 uses a signed temperature-derived ratio and a row minimum-OA threshold. ECON-5 examines the qualified preheat outlet and same-coil heating command. ECON-6 uses the bound passive-weather branch. These are distinct predicates, not aliases of one canonical economizer rule.

The two historical source labels containing “frac” are retained only in pinned source metadata. Public parameter labels state command/threshold and unit%; no fraction conversion or numeric change accompanies this editorial correction.

### Sample operands for the worked vector

| UTC clock | Explicit source-role cells |
| --- | --- |
| 2026-01-01T00:00:00.000000Z | preheat_heating_coil_outlet_air_temperature=23; discharge_air_temperature_setpoint=20; outdoor_air_intake_temperature=10; heating_valve_position_command=2; supply_fan_operating_status=1; supply_fan_command=1; operating_status=1 |
| 2026-01-01T00:05:00.000000Z | preheat_heating_coil_outlet_air_temperature=23; discharge_air_temperature_setpoint=20; outdoor_air_intake_temperature=10; heating_valve_position_command=2; supply_fan_operating_status=1; supply_fan_command=1; operating_status=1 |
| 2026-01-01T00:10:00.000000Z | preheat_heating_coil_outlet_air_temperature=23; discharge_air_temperature_setpoint=20; outdoor_air_intake_temperature=10; heating_valve_position_command=2; supply_fan_operating_status=1; supply_fan_command=1; operating_status=1 |
