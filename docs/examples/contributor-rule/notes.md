# Tutorial: pressure above an authored limit

This unregistered exercise demonstrates adding one native Python rule. It is not
an extra production rule or an ASHRAE definition. The illustrative threshold is
500Pa; a real application needs a justified threshold and commissioned signals.
Rules here are educational reference screens, not commissioned controls.

The strict comparison is false at 500Pa and true at 501Pa. Fan run proof must be
known and above 0.05. Missing pressure or proof stays unknown and resets elapsed
confirmation. Known OFF proof makes the rule not applicable. No smoothing,
operating-state or mode-change stage is declared for this exercise.

With readings at 0,60,120,180s, continuously true pressure first confirms at120s.
Only the held interval[120,180) contributes60 fault seconds. With readings at
0,50,130,190s, confirmation first appears at130s; no120s reading is invented.
The last observation holds no forward duration. Intervals exceeding3600s are
excluded and reset the streak.

The eight literal fixtures cover healthy, fault, equality, each missing role,
gap, gate OFF and irregular observations. Their expectations and derivations
were authored before the native predicate and are retained in
`hand-inputs-before-implementation.json`. These cases do not establish physical
accuracy, energy savings, source-family equivalence or other native languages.

Before interpreting a real exceedance, verify the pressure point's location,
units, fan proof, sensor condition and intended threshold. An exceeded limit
alone does not identify obstruction, leakage, a failed drive or a sensor fault.
