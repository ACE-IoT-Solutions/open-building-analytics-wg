# Physical roles and teaching boundary

The pinned role book is source evidence, not automatic approval of a local binding.
A later canonical mapping must preserve source keys while distinguishing quantity
and value kind. The current OBA vocabulary is not changed by this intake.

| Source role | Pinned upstream kind/unit | SQL history kind/unit | Required treatment |
|---|---|---|---|
| supply_condenser_water_temperature | number / degC | float8 / degC | Explicit declared condenser-water analysis station; canonical K conversion |
| weather_service_air_wet_bulb_temperature | number / degC | float8 / degC | Weather-service context and exposure qualification; canonical K conversion |
| cooling_tower_fan_command | Boolean / Binary-OnOff | float8 / dimensionless | Distinct numeric screening role; no full-speed or percent claim |
| pump_operating_status | Boolean / Binary-OnOff | float8 / dimensionless | Numeric screening proof, distinct from Boolean ontology truth |
| chiller_operating_status | Boolean / Binary-OnOff | float8 / dimensionless | Numeric screening proof, distinct from Boolean ontology truth |
| chilled_water_volume_flow_rate | number / L/s | float8 / L/s | Explicit proof ownership; canonical m3/s conversion |
| chilled_water_pump_command | Boolean / Binary-OnOff | float8 / dimensionless | Preserve this source key; no inferred condenser-pump substitution |
| operating_status | Boolean / Binary-OnOff | float8 / dimensionless | Explicit resolved-proof provenance, not inferred from other fields |

APR and FAN require the first three inputs; OPT requires only the two temperatures.
Optional proof is ranked as the original SQL states. The weather-service point
must be drawn as external context, not an invented tower-mounted wet-bulb sensor.
Water supply names do not identify a chiller/tower port or plant flow direction by
themselves. Any later schematic must expose the actual declared analysis boundary
and bind each station explicitly. It must not infer pump order, feeders or topology.

Reuse applicable numeric screening extensions from CHW only after their local
role records are registered and independently confirm the association. Do not
create a second incompatible definition or widen an existing Boolean role.
The source title's references to fan energy/full fan are screening descriptions:
these SQL predicates contain no fan power measurement or modulating speed model.
