# Sibling APAR comparison

The sibling is prior art, not an independent numerical oracle. Exact commit and
five file hashes are in [source-pins.json](source-pins.json). No sibling files
were modified and no sibling numerical evaluator was run for this intake.

| Concern | NIST witnesses | Sibling behavior | Proposed OBA APAR |
|---|---|---|---|
| Expressions/numbers |6964 Table3.1;1924 Table2 |Catalog cites1924 Table2 |6964 numbering/table inequalities, explicit later correction18 |
| Missing MAT |6964 §3.2 lists1,2,7,10,11,16,18,26,27 |Required-signal map matches |These nine remain unassessed; no MAT inference |
| Temperature/default count |6964 §3.2.3:1.7K/6;7365 Table4.1:2K/7 |types.rs111/116 uses2K/7 |1.7K/6, later values documented variants |
| Startup |7365 Appendix1 gates mode START after90min occupancy |mod.rs uses sequential occupancy, then mode clock |Explicit concurrent OBA clocks;90min raw/150min persistent initial fault |
| Fan proof |No fan input in7365 OCC pseudocode |mod.rs requires occupied=1 and fan=1 |Occupancy-only core; no silent added fan exclusion |
| Damper normalization |6964 appendix says0closed;7365 appendix subtractsDMP_MIN |mod.rs223–225 normalizes around commissioned/runtime minimum |Use later normalization explicitly; no claim that minimum position equals airflow fraction |
| Fraction target |6964 design ventilation percentage;7365 pseudocode substitutesDMP_MIN/100 |Independent target, optional dynamic flow-based context |Independent commissioned fraction; no actuator-to-flow inference |
| Mode boundaries |7365 Appendix1 strict command inequalities |expressions.rs38–55 matches |Current normalized commands; exact ties may be known residual5 |
| Smoothing |7365 Appendix1 normalized inputs and temperatures useEWMA |mod.rs clears missing signals, resets upon mode change |Declared role-local banks, current-input gate; hand-oracle reset precedence |
| Rule28 initial entry |7365 counts every mode START one-shot |First mode is baseline; later changes count |Baseline, no invented predecessor |
| Rule28 window |Table saysperhour;7365 resets every60min |Rolling, retaining event exactly3600s old |Explicit rolling `(t-3600,t]` |
| Rule28 warm-up |No full-hour guard in7365 counter |False remains unknown until complete hour; true can fault earlier |Require occupancy and continuous known hour for either result |
| Gaps |7365 runs every60s; missing intervals unspecified |mod.rs anynoncadence gap resets and skips that row |Reset sequence, then current row starts new clocks; no interpolation |
| Unknown context |Not specified for missing BAS inputs |Clears occupancy as well as mode/averages/streak |Preserve known occupancy clock; reset mode/banks/streaks |
| Live bound thresholds |6964 requires design inputs;7365 hasDMP_MIN controller input |targets.rs provides dynamic model/Property values |Explicit constant-or-column binding; no hidden fixed endpoint |

The2006 Appendix1 formula differences are not sibling defects: the sibling
intentionally follows later table expressions rather than literal pseudocode.
The intake does not claim that this comparison establishes sibling conformance
or source-complete temporal equivalence.
