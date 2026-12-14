# Open-FDD FC2: current mixed air below the adjusted envelope

The primary witness is `sql/fdd/postgres/rules/fc2_mat_low.sql` at Open-FDD
commit16b34032255f76fc4ff527c094c1b63f6f7085bd, SHA256
`ee2d347c785a29b98b330cd5aaf56356d7741862d24ad42662f83f030c99a58b`.
The exact renderer, registry and tuning catalog are separately pinned in the
source-profile registry. This is an attributed SQL variant with original OBA
teaching prose, not a claim that every Open-FDD artifact or G36 edition agrees.

## Current values and the adjusted minimum

For current own-AHU mixed, return and outdoor-intake observations M,R,O in °C,
the source fault predicate is M+eM < min(R−eR,O−eO). Temperature differences eM,
eR,eO use K. The executable SQL chooses between the adjusted inlet bounds.
Neither inlet selection nor any observation uses a trailing temperature mean.
Equality is healthy under the literal strict comparison.

Source catalog defaults are eM=eR=eO=0.638888889K and confirmation600s. The
legacy master mixTolerance has the same catalog default, but only an EXPLICIT
master override fans out to unsupplied per-sensor allowances. An explicit child
override always wins. Sending all resolved defaults as explicit inputs would
change this behavior; source-wire metadata must retain the touched key set.

A hand discriminator uses M8,R10,O11,eM0,eR0,eO3. Adjusted bounds are10 and8,
so M8 is equal to the chosen8: no fault. Selecting the raw colder return10
first would incorrectly compare8<10 and report a fault. The reverse inlet
ordering is separately covered. These distinguish the SQL/cookbook adjusted
minimum from a raw-first interpretation of the notebook presentation.

## Proof, timing and missing observations

Own nonnull fan status takes precedence over start/stop command. When status
is null, command supplies proof; proof must be strictly above0.05. Resolved
operating_status is a separate model-derived input, required when the control
requireRunProof>=0.5. No speed command is substituted for either signal.

The source registry lists supply_fan_command as both required and optional.
The versioned profile uses required-wins column shape, retaining both original
lists as source evidence. It does not add a nonnull command gate. Status1 with
a null command column can still produce a fault. Null temperatures instead
make the SQL CASE false, while source held time remains covered. Source PASS
is screening output, not proof of valid sensors or healthy mixing.

The fixed mode guard is a current-inclusive row window, sized from10min and
the declared poll cadence300s: two rows. The available partial beginning is
accepted. A fan-off row followed by one on row is still blocked by the trailing
off observation; the next on row passes. This is not the latest served-group
mode timer. No canonical G36 startup/test suppression or synthetic events are
added. The fixed maximum forward gap is3600s; a larger gap breaks confirmation
but does not reset the source row-window history.

## Worked timing and exact summary

At offsets0/300/600s choose M5,R20,O10, own status1, command1 and resolved proof1.
The thermal inequality is true at all three rows. Held durations300/300/0s
make true-streak totals300/600/600s. With default600s confirmation the labels
are false/true/true, so only the second interval contributes: fault300s,
covered600s, active600s, with no final tail. The original SQL prints
faultHours`0.08333333333333333333`, coveredHours and activeHours
`0.16666666666666666667`, and faultPercent`50.0000000000000000`.

The common counters project the exact suppressed held totals before hours
conversion. They do not multiply rounded hours back to seconds. Source coverage
may exceed active time; neither counter establishes sensor completeness.
A source-global absence of proof preserves nullable fault fields and projects
zero common counters with source_no_run_proof. Empty history has no grouped
source summary row and uses no_data. Exact decimal strings retain PG scale.

## Variant and evidence boundaries

Canonical g36.mzvav.fc02 uses independently smoothed temperatures, elapsed
startup/group-mode controls and unknown assessment for missing evidence. This
SQL variant uses current temperatures, the row guard, CASE false and
retrospective forward confirmation. Do not silently share the canonical fold.
The paired cookbook implements an adjusted minimum too; direct function output
is not the full pandas runner's proof, delay and coverage behavior. The notebook
raw-first branch is a distinct artifact, not grounds to misstate executable SQL.

Thirty individually authored input histories and manual raw contracts were
frozen before any source-query replay. They cover all seven vector kinds,
each temperature missing, null command with status proof, proof fallback and
disabling, missing-streak resets, row restart, exact/oversized gaps, irregular
and fractional holds, empty/single input, coverage exceeding active time,
current-vs-mean discrimination and explicit legacy-master/child precedence.

Final literal expected arrays, exact decimal sourceSummary strings and counters
are honestly labeled ORACLE in the case basis. They come from the exact pinned
original renderer/template on PostgreSQL17.12, with projection-only access to
original raw/confirmed/held fields. All30 independently authored raw contracts
matched. No private production codec, new OBA fault predicate, numerical AST
or canonical G36 engine generated these expectations. Native implementations
and deployed teaching pages were absent at this pre-native freeze. Subsequent
admission retains these expectations; the card and conformance matrix report
current native capabilities and their limits.
