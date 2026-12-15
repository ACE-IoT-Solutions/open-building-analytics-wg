# Mechanical cooling without integrated economizing

This is an original pre-native teaching contract for the pinned Open-FDD SQL profile.
It is not a commissioned control, an implemented evaluator or a healthy-equipment test.

The source comparison is: 15.555556 <= web DB <22.222222, web DP <15.555556, cooling >1 and damper <90.

Dry-bulb and dew point are independent web observations. Neither BAS outdoor temperature nor relative humidity silently supplies a missing web operand.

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

$$c(t)=T_{lo}\le T_{wx}(t)<T_{hi}\ \land\ T_{dp}(t)<T_{dp,max}\ \land\ k(t)>k_{min}\ \land\ d_{oa}(t)<d_{int}$$

| Symbol | Meaning |
| --- | --- |
| T_{wx}, T_{dp} | web weather dry-bulb and dew point, degC |
| k | cooling valve command, % |
| d_{oa} | outdoor-air damper command, % |
| T_{lo} | free-cool dry-bulb minimum |
| T_{hi} | free-cool dry-bulb maximum |
| T_{dp,max} | free-cool dew point maximum |
| k_{min} | cooling valve open minimum |
| d_{int} | integrated-economizer damper |

Optional role bindings that are omitted remain null, even when a same-named extra column exists. Own-fan command and proof remain start/stop values in unit1; actuator commands and minimum outdoor-air settings remain percent. Weather dry bulb and dewpoint are passive qualified web observations, not BAS sensors. ECON-5 needs the complete same-coil assertion before inspecting rows.

## Worked fault vector

The immutable `base-dewpoint-only-sidecar` vector has the following original clock coordinates and reviewed labels. Each positive forward delta up to and including 3600 seconds contributes its exact duration. A delta greater than 3600 seconds contributes zero and breaks confirmation; the final row contributes zero. These completed-batch labels are retrospective.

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
| 2026-01-01T00:00:00.000000Z | outdoor_air_intake_damper_position_command=89; cooling_valve_position_command=2; weather_service_air_temperature=20; weather_service_air_dew_point_temperature=; supply_fan_operating_status=1; supply_fan_command=1; operating_status=1 |
| 2026-01-01T00:05:00.000000Z | outdoor_air_intake_damper_position_command=89; cooling_valve_position_command=2; weather_service_air_temperature=20; weather_service_air_dew_point_temperature=; supply_fan_operating_status=1; supply_fan_command=1; operating_status=1 |
| 2026-01-01T00:10:00.000000Z | outdoor_air_intake_damper_position_command=89; cooling_valve_position_command=2; weather_service_air_temperature=20; weather_service_air_dew_point_temperature=; supply_fan_operating_status=1; supply_fan_command=1; operating_status=1 |
