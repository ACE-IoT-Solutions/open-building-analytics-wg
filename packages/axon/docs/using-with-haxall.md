# Using the library with Haxall

Build the pinned runtime and Xeto library using the package README, then load `aceiot.oba`
in your Haxall host. Each rule accepts `(history, numericOverrides)` and returns a grid
with original-row verdicts/diagnostics and `summary`/expanded `timeline` metadata.

## Bind the actual equipment

Use [the role registry](../../../spec/roles/oba-roles.json) to find candidate points, then
confirm the equipment relationship, physical location and canonical unit. For FC01:

| Role | Haystack candidate markers | Canonical value |
| --- | --- | --- |
| discharge_air_static_pressure | discharge air pressure sensor | Pa |
| discharge_air_static_pressure_setpoint | discharge air pressure sp | Pa |
| supply_fan_speed_command | vfd speed cmd | % |
| supply_fan_operating_status | fan run sensor | unitless numeric status |
| zone_group_mode_last_changed_at | no physical tag binding | Unix seconds, `sec` |

The fan candidates must belong to the selected AHU's supply fan. Require a single reviewed
binding per role; marker matches alone do not establish equipment scope. The mode role is
the latest actual change timestamp across **all** served groups, supplied explicitly.
Missing evidence remains missing. Other rules' operating-state and four coil reference
stations also require explicit binding; the registry declares where no exact tag mapping
exists. Reference stations are not inferred from MAT/SAT or assumed component ports.

## Read history

Enable/configure `hx.haystack` in the host for an authorized Haystack connection. The
connector exposes [Haystack history requests](https://haxall.io/doc/hx.haystack/Funcs.html),
including the `hisRead` operation:

```axon
conn: @yourConfiguredConnector
candidates: haystackReadAll(conn, point and equipRef==@yourAhu and discharge and air and pressure and sensor)
if (candidates.size != 1) throw "Review pressure point binding"
pressure: candidates.first
pressureHistory: haystackCall(conn, "hisRead", [{id: pressure["id"], range: "2026-01-01,2026-01-02"}].toGrid)
```

Haxall's documented [convenience history examples](https://haxall.io/doc/hx.doc.haxall/AxonUsage)
have host-specific availability; the connector/API request above is the Haxall path used
here. A collection adapter must produce aligned snapshots with one `ts` column and the
canonical role-named columns. Preserve missing values and actual gaps. Do not substitute
row-position joins or interpolation for reviewed time alignment. Convert values to the
canonical units before calling the rule; the library validates units and does not convert.
For a reviewed Boolean fan-status point, explicitly map true/false to numeric1/0 in
the collection adapter while retaining unknowns. Typed rule inputs do not coerce Boolean
or text cells. Temperature measurements use°C and uncertainty/rise parameters useK as
declared by each card. Use strictly increasing UTC DateTimes aligned to milliseconds. Unsupported finer grid or
control timestamps fail closed. Typed numerical classifier utilities accept Float64 Unix
seconds separately; CSV fractions are retained until conversion to that numerical format.

## Evaluate a snapshot grid

This small hand example uses a known mode change one hour before the first observation:

```axon
r: {ts: fromJavaMillis(1767225600000, "UTC"), discharge_air_static_pressure: 100Pa, discharge_air_static_pressure_setpoint: 250Pa, supply_fan_speed_command: 100%, supply_fan_operating_status: 1, zone_group_mode_last_changed_at: 1767222000sec}
history: [r, r.set("ts", fromJavaMillis(1767225660000, "UTC"))].toGrid
result: obaFc01(history, {smoothingSeconds: 0sec, confirmationSeconds: 0sec})
result.meta["summary"]
```

Both rows fault; active, covered and fault durations are 60 seconds. Omitted overrides
use the card defaults. Supply unit-bearing override numbers, such as `300sec` or `25Pa`.
The rule binds its role units, gates and parameter bounds internally. The standalone
classifier takes an explicit supplied/derived binding described in
[the state contract](../../../spec/operating-state.md); no classifier is guessed for a rule.

## Store the screening result

Provision a separate Boolean history point in the destination with UTC timezone and
retain assessment quality. The [history-write protocol](https://haxall.io/doc/ph.doc/Ops)
uses the point ID in grid metadata and timestamp/value rows:

```axon
writes: result.toRecList.findAll((row) => row["confirmed"] != null).map((row) => {ts: row["ts"], val: row["confirmed"]}).toGrid.setMeta({id: @yourDerivedFaultHistory})
haystackCall(conn, "hisWrite", writes)
```

Retain the full result grid/summary as well. Unknown assessments are not false; omitted
history writes do not clear a last-known current value. Store quality separately when a
consumer needs a current verdict, and skip the request when `writes` is empty. The host
owns scheduling, history persistence and point provisioning.

The pure tag-selection, evaluation and write-request portions are executed by
`harness/guide_example.py` against the compiled library. Connector reads/writes require
your configured project and were not executed by the offline acceptance harness.
