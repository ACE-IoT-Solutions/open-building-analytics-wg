# Required ECON-5 physical assertion

economizer_binding.preheatCoilBinding is required for ECON-5 only. It has exactly:

| Property | Type and value |
| --- | --- |
| coilId | A string with meaningful non-whitespace content identifying the caller's coil |
| heatingCommandRole | Exactly heating_valve_position_command |
| leavingAirTemperatureRole | Exactly preheat_heating_coil_outlet_air_temperature |
| sameCoil | Boolean true, without numeric/string coercion |
| evidenceRef | A meaningful caller-owned model or source locator string |

Unknown properties, missing fields, false or numeric sameCoil, wrong roles, nonstrings
and whitespace-only identifiers/locators refuse as invalid_binding before input
evaluation. Parameter validation retains priority. Other conditions reject this property.

This is a caller assertion, not model discovery. The generic AHU heating command must
control the same preheat coil whose downstream temperature is measured. The evaluator
must not infer that relation from role spelling, sensor values, MAT/SAT aliases or a
point name. It must not fetch evidenceRef. Binding does not prove commissioning or
physical correctness; the caller/source review is responsible for the assertion's truth.

This qualification changes no threshold, default, source predicate or counter. It is an
explicit OBA binding requirement for honest application of the source rule, not an
additional run-time fault gate. A valid qualifier is still required for empty history or
a row whose current CASE would be false. No synthetic station/history is supplied in
this blind packet.
