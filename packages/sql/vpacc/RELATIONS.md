# Native VPACC relational boundaries (unexecuted source draft)

`vpc_input(source_row BIGINT,tick BIGINT,occupied SMALLINT)` contains admitted
original-order exact microticks and the explicitly encoded occupied value1/0/null.
All shape/identity/clocks have already passed admission; no channel cell is read
while loading this table. `vpc_params` is one trusted row with `channel_key`,
`mu/sigma/k_plus/k_minus/h_plus/h_minus/coverage_floor` finite binary64 values.

The readiness SQL determines occupied elapsed and ready rows. Only after this
native result exists does transport consume ready reheat command cells into
`vpc_command(source_row,command DOUBLE PRECISION)`; non-reheat has no command.
The command stage determines whether temperatures are demanded, preserving
commanded-open shortcircuit and missing-command precedence. Transport consumes
only demanded role cells into `vpc_cells(source_row,a,b,c DOUBLE PRECISION)`.
Plain cell kind/unrepresentable input conversion becomes null; eligibility such
as inverted setpoints and command range belongs in SQL.

Role mapping: airflow(a=flow,b=flowSetpoint); zone-temperature(a=zoneTemperature,
b=heatingSetpoint,c=coolingSetpoint); reheat-differential(a=downstreamTemperature,
b=upstreamTemperature). Names/units are fixed registry identities, never inferred.

This engine-guided transport split avoids eager conversion of ignored numeric
lexemes or invocation of caller conversion methods. The adapter executes no
predicate, CUSUM, warmup, gate or summary equation. Backend results, exact native
input bits, demanded row IDs and full outputs must be retained before comparison.
All three candidate SQL cards remain unavailable; no statement has been parsed or
executed. Recursive chart/summary and complete installed boundary are still pending.
