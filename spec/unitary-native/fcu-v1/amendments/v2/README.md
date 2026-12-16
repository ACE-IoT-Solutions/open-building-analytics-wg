# FCU native transport freeze amendment v2

This pre-native amendment resolves two ambiguities found by independent review of
05e85be8. The transport ID and scientific policy are unchanged. No native candidate
exists, and no runtime/capability or historical scientific authority changes.

The v2 handoff manifest supersedes the v1 manifest as the author-packet allowlist.
The original v1 manifest,13-member packet,45 controls and custody remain byte-exact.
Read this amendment after the original contract: it supersedes only geometry
qualification and equipment-history admission ordering below. The remaining v1
contract and schema requirements continue to apply. These rules are explicit OBA
transport consistency decisions grounded in the reviewed binding conventions, not
new ASHRAE equations or invented physical evidence.

## Station qualification and fan correction

`temperatureGeometry.returnSensor` and `supplySensor` are exact physical
station-witness identifiers, not dynamic column names or free display captions.
They attest the fixed registry R and S measurements, respectively. They need not
be literally R/S or match a CSV column name. They are nonempty distinct strings:
repeating the same identifier cannot qualify two distinct physical stations. Never
trim, case-fold, infer aliases or use the identifier to discover another column.

For FC4, geometry.coilPath is cooling; for FC5 it is heating. Required geometry
applies only when every selected structural prerequisite is true. Structural
absence does not require fabricated geometry. Any geometry supplied even on a
structurally unavailable request must satisfy its own qualification and the
selected FC4/FC5 path. Geometry on other FCU conditions still obeys the existing
schema, distinct-station and internal fan-coherence checks; it introduces no new
predicate or role requirement on those conditions.

Existing finite0..20K binding bounds continue to apply. When pairIncludesFan=false,
includedFanRiseK is exactly0. When true, includedFanRiseK equals
nominalPhysicalFanRiseK; commissioned nominal0 remains allowed. Do not force the
published nominal0.5K into an explicit commissioned binding. Ordinary numeric
equality treats signed zero as equal but does not erase its retained representation.
After typed parameter validation, effective includedFanRise still equals supplied
includedFanRiseK. No correction sign changes: FC4 subtracts; FC5 adds.

Within binding admission, existing schema/shape errors come first using existing
schema property order; then installed flags, family/hardware identity; required
returnSensorInstalled and required geometry; selected coilPath; distinct station
identifiers; fan coherence; then role-channel collisions. A wrong selected path
uses /unitaryBinding/temperatureGeometry/coilPath. Equal identifiers use
/unitaryBinding/temperatureGeometry/supplySensor. Fan incoherence uses
/unitaryBinding/temperatureGeometry/includedFanRiseK. These reuse the existing
binding code invalid_configuration and message `FCU binding is invalid.`
The later parameter/binding disagreement remains the parameters error at
/parameters/includedFanRise, after parameter types/bounds/defaults are established.

## Optional equipment history and error precedence

The early equipment group checks only static equipmentId/binding.hardwareId
identity. It does not inspect any equipment_id history cell. Presence of that
optional column is unchanged: do not require it when root/binding identity is
already sufficient under v1.

Complete ALL column/scalar shape and length checks first, including sentinel
columns. Then validate the complete original clock. Next, if equipment_id is
present, scan its cells in ascending row order: each must be a literal string
exactly equal to equipmentId. Null, Boolean, number, nonfinite numeric token,
other string or label with different spelling is an identity refusal; no coercion,
normalization or row-unknown repair. This check precedes structural omission and
required predicate-column presence, so omitted conditions cannot conceal mixed
hardware history.

The exact new refusal is invalid_configuration at /columns/equipment_id/{row},
message `Equipment history identity is inconsistent.` No caller cell is echoed.
A nonarray/wrong-length equipment_id has the existing columns error at
/columns/equipment_id; a container cell has the columns error at its row pointer.
Malformed parameters/windows beat every column error or identity mismatch. Every
column shape/length failure beats identity mismatch, even in another column.
Every invalid original timestamp beats identity mismatch. Multiple mismatches
choose the first row. The amendment error-policy inserts history.equipment after
clock and before required.column; all other ordered groups and messages stay exact.
