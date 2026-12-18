# Preheat over-conditioning

This is an original teaching contract for the pinned Open-FDD SQL profile.
Native Python, Rust and R provide qualified batch screens. These educational reference
screens are not commissioned controls or healthy-equipment tests.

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

Python, Rust and R provide separate native fixed-profile batch APIs, with Rust/WASM worked examples. SQL and Axon remain unavailable; the current CDL profile is not expressible. Original teaching prose and figures use CC BY4.0; upstream source code remains MIT-attributed. Educational reference screening logic is not commissioned controls. Reviewed expectations are immutable; literal native conformance does not establish field accuracy or commissioned applicability.

## Comparison and symbols

This is the row predicate after the pinned native SQL gates, not a canonical timing equation or an executable expression tree. The source CASE returns raw1 only for SQL TRUE and raw0 for FALSE or NULL; it preserves its own missing-value checks, lazy branches and float8 operation order. Confirmation, held durations, suppression and exact summaries follow the separate procedural contract. Eligible source arithmetic overflow refuses the whole batch as source_execution_error/SQLSTATE22003.

$\text{Row predicate after native gates:}\quad \begin{gathered}c(t)=\bigl(h_0(t)>h_{min}\bigr)\land\Bigl[\bigl(T_{oa}(t)>T_{sp}(t)\land T_{ph}(t)-T_{oa}(t)>\Delta_{over}\bigr)\lor\bigl(T_{oa}(t)<T_{sp}(t)\land T_{ph}(t)-T_{sp}(t)>\Delta_{over}\bigr)\Bigr]\\ h_0(t)=\operatorname{COALESCE}(h(t),0)\end{gathered}$

Keep both strict outdoor-versus-setpoint branches. Equal outdoor temperature and target make both branches false, even for a high preheat outlet. Do not replace them with preheat greater than max(outdoor,target) plus tolerance. Missing heating command is literal COALESCE with zero; missing required temperatures produce raw0. The complete preheatCoilBinding must assert the same coil for the heating actuator and leaving sensor before row evaluation.

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $c(t)$ | Current SQL comparison after native gates; SQL TRUE yields raw1, FALSE or NULL yields raw0. This is not confirmation. | 1 |
| $T_{ph}(t)$ | Qualified temperature downstream of bound preheat coil; not inferred MAT/SAT. | °C |
| $T_{sp}(t)$ | Explicit current discharge-air temperature setpoint consumed by source. | °C |
| $T_{oa}(t)$ | Current measured BAS outdoor-intake temperature; never passive web weather. | °C |
| $h(t)$ | Heating command controlling same physically qualified preheat coil. | % |
| $h_0(t)$ | Literal SQL COALESCE of same-coil heating command with zero, percent. | % |
| $h_{min}$ | Strict same-coil heating command open threshold. | % |
| $\Delta_{over}$ | Strict selected preheat temperature-rise threshold; temperature difference. | K |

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
