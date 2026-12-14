# Open-FDD FC3: current mixed air above the adjusted envelope

The primary witness is sql/fdd/postgres/rules/fc3_mat_high.sql at commit
16b34032255f76fc4ff527c094c1b63f6f7085bd. Its exact SHA256 is recorded with the
card's immutable source-profile binding. The original renderer, catalog and
cookbook are separately pinned; a symbolic notebook branch is a variant witness,
not permission to change the executable SQL.

## Equation, defaults and measurement scope

The current own-AHU temperatures M,R,O are mixed, return and outdoor-intake
observations in °C. The source predicate is M−eM > max(R+eR,O+eO), with K
allowances. Each inlet allowance is added before choosing the larger bound.
There are no independent temperature means and no supplied G36 operating state.
Source catalog defaults are eM=eR=eO=0.638888889K and confirmation600s.

M13,R11,O10,eM0,eR0,eO3 gives adjusted bounds11 and13, so the strict comparison
13>13 is false. Choosing the raw warmer R11 first would incorrectly yield a
fault. A reversed-inlet case independently exercises the other branch. With
zero allowances, exactly M20,R20,O10 is healthy, while the binary64 successor
M20.000000000000004 is a strict fault once the source startup guard is ready.

The legacy mixTolerance master only affects unsupplied children when explicitly
overridden. It does not override an explicitly supplied eM/eR/eO. Keeping the
explicit override key set is part of source fidelity, not optional UI metadata.
Source catalog defaults and cookbook fallback constants are artifact-scoped;
direct function output is not the full pandas runner's proof/timing screen.

## Two row guards, not elapsed G36 timers

Both fixed source mode and startup delays are10min. Declared cadence300s makes
each current-inclusive row window two observations. The mode guard accepts an
available partial beginning with no off/unknown fan observation. In contrast,
the startup guard requires the complete two-row count and all fan-on entries.
Thus the first observation is blocked even when its fan proof is known on.

Own nonnull status wins over command, otherwise command supplies proof; on means
strictly above0.05. The resolved operating_status gate is separate. Disabling it
does not disable startup or invent own fan evidence. Required-wins dedup retains
the source duplicate required/optional command metadata as column shape only.
A null required command cell can still pass when status proves the fan on.

Oversized elapsed gaps zero the preceding forward hold and break confirmation,
but the source startup/mode row banks survive. A declared cadence600s instead
makes each guard one row, even when actual observations happen300s apart.
Cadence is not inferred from timestamps. Neither behavior is canonical elapsed
startup or the latest served-group mode-change suppression. No test-mode override
or synthetic control events are introduced.

## Worked source timing

For offsets0/300/600/900s, M30,R20,O10 and fan/resolved proof1, the inequality is
true but the startup row count makes raw false/true/true/true. Held durations
are300/300/300/0s. The true streak starts at row1 with300s, reaches600s at row2
and stays600s at the zero-tail last row. Default confirmation600 therefore gives
false/false/true/true, counting300fault seconds and900covered/active seconds.

The exact source output retains faultHours`0.08333333333333333333`,
coveredHours/activeHours`0.25000000000000000000` and
faultPercent`33.3333333333333333`. Common SI counters come directly from
source-suppressed held microticks before hours division. No epoch-float
subtraction or rounded-hours multiplication substitutes for these totals.

Null observations become CASE false while source covered time remains. Source
PASS therefore means screening output, not complete sensor assessment. Global
proof absence preserves null fault fields, common zero counters and a specific
not-assessed reason. Empty history has no grouped sourceSummary row; a single
row has no forward held time and also fails complete startup at default cadence.

## Canonical crosswalk and pre-native evidence

Canonical g36.mzvav.fc03 uses independent means, elapsed startup/group-mode
suppression, bounded test controls and unknown missing assessment. This source
variant preserves current values, full startup row count, CASE false and
retrospective current-hold confirmation. No common numerical fold is assumed.

Thirty individually authored input histories/manual raw contracts cover all seven
kinds, adjusted-maximum ordering, strict equality, master/child precedence,
current-vs-mean, required sensor nulls, fan-status fallback and precedence,
resolved proof controls, missing streak breaks, restart rows, exact/oversized
gaps, irregular/fractional holds, empty/single histories and declared cadence.
The input contracts were frozen before original-source SQL execution. All30
manual raw predictions match that independent source oracle.

Final literal flags, exact decimal strings and source-derived counters are labeled
ORACLE in each case, not asserted to be entirely hand-derived. The exact pinned
original renderer/template on PostgreSQL17.12 supplied those observations with
projection-only access to original raw/confirmed/held fields. No private OBA codec,
new fault kernel or numerical AST generated them. Implementations were absent
at this pre-native freeze. Subsequent admission retains these expectations;
the card and conformance matrix report current capabilities and their limits.
