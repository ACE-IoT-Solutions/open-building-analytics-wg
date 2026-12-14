# Open-FDD FC4: completed-hour destination-state hunting

Primary witness: sql/fdd/postgres/rules/fc4_os_hunting.sql at Open-FDD commit
16b34032255f76fc4ff527c094c1b63f6f7085bd, SHA256
92ef1b985da453f201ac81ec1c705977d81e4f0100f2b95d832f69cd7f271abe.
The numbered card algorithm presents this procedural source faithfully; no
canonical rolling-transition expression or numerical AST substitutes for it.

## The source classifier is a separate algorithm

Own fan status, when nonnull, takes precedence over start/stop command. On means
strictly above0.05. Off/unknown fan gives source state0. Otherwise priority is:
current cooling command>0.1 gives3; current damper command>0.5 gives2; current
heating command>0 gives4; otherwise1. Commands use percent: the executable
0.1/0.5 literals are0.1%/0.5%, not10%/50%. Missing actuator comparisons fall
through; a fan-on row with all actuator cells null becomes state1.

Source4 means heating after the cooling and damper priority branches. It is not
canonical G36 operating state4. There is no supplied operating_state role,
coil topology or endpoint classifier in this source profile.

## Destination counts, proof filtering and noncausal labels

First filter the state sequence to resolved-proven rows when requireRunProof
is enabled. LAG compares that filtered sequence across elapsed gaps and UTC
hour boundaries. The first row is not an entry. Destination0 is not counted;
a changed nonzero destination is. Count entries separately into1/2/3/4 in the
UTC clock hour containing the destination row. Completed counts are joined
back to every row in that hour. Any one destination count strictly greater
than maxEntriesPerState triggers the hourly condition. Default threshold5
means six entries into one state, not six total transitions.

The source comment suggesting a transition across unproven time cannot be an
entry must be read with the executable LAG: the rows in the middle are removed,
then two different remaining endpoints DO form an entry. An unproven flap whose
proven endpoints stay the same contributes no entry. Both cases are explicit
pre-native discriminators; a comment does not override the query.

Raw then checks resolved proof and carried mode-known/on. It does NOT recheck
own fan at the labeled row. For states1/3/0/3 with threshold1, there are two
entries into3. All four proven rows are labeled raw true, including fan-off0.
The same occurs for an unknown own-fan row deriving0 when other rows supply
global own proof. This surprising source behavior is preserved, not normalized
into a physical assessment gate. The sample-running floor still affects summary.

## Carried operating mode and held coverage

If operating_mode_status is null everywhere, the literal source treats mode
as known/on. This is a source fallback, not evidence of actual site mode.
If any mode observation exists, a missing prefix is unknown; later values carry
forward while age<=3600s. Mode>0.05 is on. Age is checked at original rows only;
there are no synthetic expiry events. Exactly3600s age is accepted.

Unknown mode makes raw false and its forward held interval zero. Known-off mode
makes raw false but keeps held coverage. Entry counts themselves do not filter
mode-known/on. A future known mode can therefore make a preceding null prefix
unknown instead of the globally-unbound fallback; this retrospective distinction
must remain visible rather than described as an online causal model.

Original forward intervals must be positive and<=3600s. Oversized gaps zero
that interval and break confirmation but do not reset LAG state or hour counts.
The last row has no forward tail. Source true-streak sums include the current
forward hold, and default confirmation is3600s. Completed-hour counts and forward
holds mean streaming output is not supported by this profile.

## Worked default example

At offsets0/300/.../3600s choose states1/3 alternating, thirteen observations.
Within the first UTC hour the initial1 is not an entry; entries into3 total6
and into1 total5. Thus threshold5 labels all first12 raw rows true. The row
at3600 belongs to a new hour with only one entry into1, so its raw is false.

Held durations are300s at each first12 row and0 at the last. The true streak
reaches3600s only at offset3300, so default confirmation labels that row alone
true. Fault time is300s, covered and active3600s. This does not mean an online
fault was available at the first observation; it is a retrospective label.
The timing figure records the counts and arrays with the case's source links.

Exact sourceSummary decimal strings preserve PostgreSQL17.12 scales. Common
SI counters project source-suppressed exact held totals before hours conversion.
Global absent own/resolved proof preserves nullable source fault fields, while
source running-sample fraction below5% suppresses fault even if internal
confirmed holds exist. These are source screening results, not sensor completeness.

## Variant and pre-native evidence boundary

Canonical g36.mzvav.fc04 consumes supplied canonical operating_state and counts
rolling transitions with elapsed activation/group-mode/test controls. This
variant derives priority states, filters the LAG sequence, counts completed
UTC-hour destinations and carries source mode. They are deliberately separate
IDs. Direct cookbook code is comparison evidence, not permission to silently
replace the SQL's thresholds, timestamp type or nullable summary arithmetic.

Thirty-three individually authored histories and manual raw contracts were
frozen before exact original SQL replay. All seven kinds are present, plus
strict destination boundaries, first-row exclusion, per-destination versus
total transitions, literal command thresholds, branch priority, missing inputs,
status proof, off/unknown retrospective labels, filtered LAG bridges, hour/gap
crossing, global versus prefix missing mode, exact mode age and known-off mode.
Every manual raw contract matched the independent source oracle.

Final literal arrays/counters/decimal strings are honestly ORACLE-derived from
the pinned original renderer/template, not a new OBA kernel or numerical AST.
The numbered algorithm/figures and hand contracts precede native implementation.
Implementations were absent at this pre-native freeze. Subsequent admission
retains these expectations; the card and conformance matrix report current
capabilities and their limits. No universal G36 compliance is claimed.
