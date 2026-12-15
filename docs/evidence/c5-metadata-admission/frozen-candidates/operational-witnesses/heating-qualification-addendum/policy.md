# Initial two-sided zone qualification and approved reporting policy

Root approved this bounded initial configuration before these three literal
controls were authored. All earlier source/operational/addendum bytes remain
immutable; no old input or expected value changes.

The initial two-sided zone-temperature condition requires an explicit static
usableHeating=true qualification. False makes that condition structurally
unavailable; omission is invalid configuration. Other qualified channels remain
independent. Do not infer this flag from current reheat command, weather, season,
a missing heating point or a neighboring device. The6994 no-reheat/one-sided
adaptation remains a separately named future variant, not a silent disablement
of the lower chart in this initial policy. Legitimate structural omission does
not require statistics for an unavailable channel, while malformed metadata
continues to refuse admission.

The named OBA summary order and explicit reporting coverageFloor0 proposed in
b4ba8d60 are approved: known-occupied active denominator including warmup,
retained unknown-occupancy diagnostics, strict positive held fault duration,
positive coverage followed by its configured floor, unresolved reason priority
and zero future duration for the final row. This does not convert an aggregate
pass into proof that every sample was known or a coil was healthy. Endpoint
alarm/crossing diagnostics remain visible even when held fault duration is0.

Separate kPlus/kMinus and hPlus/hMinus are explicit configurable C5 extensions.
The published6964 introductory recurrence uses a common slack k and common h;
numerical choices are not universal NIST defaults. A symmetric explicitly supplied
configuration maps to the current S4 cusum contract. Asymmetric configuration
needs its own additive representation/support before an implementation can claim
that scope. The existing S4 operator and all0.2/0.3 cards are unchanged here.

This addendum settles the policy questions, not a live schema or implementation.
No evaluator, calibration fitter or expected generator was used.
