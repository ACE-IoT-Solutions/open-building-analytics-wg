# Proposed role and schema boundary

No registry edits are made. Airflow needs own terminal measured flow and **active terminal flow setpoint**, both m³/s. An AHU minimum OA demand or damper command is not that setpoint. Occupancy needs an explicit current occupied truth binding with declared raw encoding; unknown is distinct from false. No schedule inference is authorized.

Zone needs the specifically served zone's temperature and current active heating/cooling targets, °C. Static usableHeating=true qualifies this initial two-sided profile; false omits it, omission refuses configuration. Do not infer from season or a missing valve.

Reheat needs terminal reheat command in%, not feedback or AHU heating, and qualified upstream/downstream air references in°C. A specifically serving AHU supply reference is allowed only as the report's explicitly commissioned approximation; it is not an exact coil port. Fan/duct gain belongs in that qualified baseline. No discharge sensor means this channel is unavailable.

Each available channel needs finite signed mu, positive sigma, nonnegative directional slack and positive directional limits; no universal values. Mean/sigma use the signed error's physical unit, not absolute-temperature offsets. Hardware, error-definition, quantity/unit,60s cadence and commissioned interval/method/provenance must agree. Separate directional controls are a named extension of the published common k/h. Global schema/result shape remains unresolved pending independent review; existing S4 and all live0.2/0.3/0.4 behavior remain unchanged.
