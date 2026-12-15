# Closed role and physical scope

Required and optional roles are preserved per condition in metadata/ECON-*.json.
Use required-wins dedup when a role appears in both lists. Column presence is not a
nonnull sample gate. Never infer an omitted optional binding from a convenient column.

| Canonical role | Unit | Meaning |
| --- | --- | --- |
| supply_fan_operating_status | 1 | Own AHU supply-fan start/stop proof; not fan speed |
| supply_fan_command | 1 | Own AHU supply-fan start/stop command; not fan speed |
| operating_status | 1 | Explicit caller-resolved equipment operating proof |
| outdoor_air_intake_damper_position_command | % | Own AHU outdoor-air damper command, not measured position |
| outdoor_air_intake_temperature | degC | Measured BAS outdoor intake temperature |
| weather_service_air_temperature | degC | Qualified passive web dry-bulb observation |
| weather_service_air_dew_point_temperature | degC | Qualified passive web dewpoint observation |
| cooling_valve_position_command | % | Own AHU mechanical cooling command |
| mixed_air_temperature | degC | Qualified mixed-air measurement |
| return_air_temperature | degC | Qualified return-air measurement |
| outdoor_air_intake_minimum | % | Bound minimum-OA percentage; not actual flow or a guessed damper target |
| preheat_heating_coil_outlet_air_temperature | degC | Qualified sensor downstream of the relevant preheat coil |
| discharge_air_temperature_setpoint | degC | Explicit current discharge-air temperature target |
| heating_valve_position_command | % | For ECON-5, command controlling that same qualified preheat coil |

The generic heating command name alone does not identify a preheat actuator. The
additional qualification in PREHEAT-QUALIFICATION.md is mandatory. Do not alias generic
MAT/SAT into a preheat outlet or a different coil's command into its actuator.

Percent inputs remain percent even near zero. Do not divide by 100 or guess a fraction
from magnitude. Start/stop proof conventions are numeric; finite values use the exact
source threshold. Do not add a physical-domain clamp or replace source null semantics
with a universal all-role completeness condition.

Web weather is never BAS outdoor temperature. Relative humidity is not dewpoint. The
sidecar is explicit passive input for its associated context, not permission to perform
network lookup or model traversal. equipmentId and proof provenance are explicit caller
assertions; numeric roles cannot infer equipment identity or feeder relationships.
