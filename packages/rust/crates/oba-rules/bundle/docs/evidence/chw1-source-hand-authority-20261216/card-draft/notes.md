# A low temperature rise in a chilled-water loop

A return-water temperature only slightly above the supply can indicate water
moving without the intended heat pickup. This screen asks about that difference
while explicit plant proof says the equipment is running. It neither identifies
a valve defect nor selects a control action.

Supply and return must belong to one qualified water loop at the same analysis
boundary. The source wire uses Celsius, L/s, kW, A and a declared numeric command.
Canonical role metadata should remain SI; any source adapter must state conversions
explicitly. Mathematical Celsius/K difference equivalence is not a proof that
binary64 offset subtraction preserves every comparison boundary.

The instantaneous condition is return minus supply strictly below the selected
minimum, default 2.222222 K. A row also needs resolved run proof, ranked physical
proof, present temperatures and startup readiness. At a five-minute nominal
cadence, startup admits the third consecutive on observation. It is not an elapsed
fifteen-minute wait for an irregular history.

For six five-minute samples, supply 6/return 7 and pump/resolved proof 1, the condition is suppressed on the first
two rows while all five forward holds remain covered. The fault streak reaches 900 eligible seconds on the fifth
observation; only that observation's 300-second hold counts as fault. The last
observation has no forward hold. Thus 300 of 1500 seconds fault, or 20%. An exact
difference 2 against a chosen minimum 2 is false. Confirmation counts its crossing
interval whole, without splitting it or backfilling earlier intervals.

Resolved proof supplies the denominator independently of physical startup. Known
off physical proof can coexist with positive active time. NULL temperatures
suppress the condition without removing SQL coverage; missing resolved proof under
the enabled gate instead gives an unassessed group aggregate. Zero fault hours
alone establish none of those contexts.

These are educational screening semantics from a pinned open-source SQL rule,
not commissioned controls or an organization endorsement. Pandas has distinct
proof, quality and output behavior. This unregistered draft has all targets NIM
and has executed neither candidate nor upstream oracle.
