# C7 hand arithmetic and temporal discrimination plan

These are independently reasoned scalar and timing examples for contract review,
not generated expected files, complete vectors or native execution evidence.
No FDD implementation, AST evaluator or numerical Modelica model was invoked.
Defaults/cadences not mentioned below are deliberately bypassed only in future
explicit fixture parameters. Full fixture inputs and seven required kinds must
be authored after the profile/role/eligibility policies are frozen.

## Exact scalar comparisons

- FCU2, heating state: mean SAT17, current target18, error1 and H99 gives
  17<17 false. SAT16.5 makes the strict comparison true. H98.999 fails the
  separate full-command boundary even with SAT16.5; H99 passes it. These use
  a current command, not the command's history mean.
- FCU3, cooling state: mean SAT19, target18, error1 and C99 gives19>19 false;
  SAT19.5 makes it true. A ramp in current target must not be averaged with SAT.
- Use commissioned errors3K and4K to make RSS exactly5K without a rounded
  irrational test oracle. With included fan0.5K, FCU4's threshold is4.5K:
  RAT20/SAT15.5 reaches equality and faults; RAT20/SAT16 does not. Using +fan
  incorrectly moves the threshold to5.5 and reverses the equality case.
- With the same RSS and fan, FCU5's final-source rise threshold is5.5K:
  SAT25.5/RAT20 reaches equality and faults; SAT25/RAT20 does not. An erroneous
  <= comparison would report the smaller rise and reject the larger one.
  The independent visual redline check confirms the surviving >= comparator.
- A normal fan-only rise with RAT20/SAT20.5 has signed differences−0.5/+0.5;
  neither exceeds these4.5/5.5K thresholds. Do not introduce abs() into either
  inactive-coil test.
- FCU1 transition maximum7: count7 is not a fault; count8 is. Deadband state2
  must still evaluate this condition under the surviving all-four-states table.
- SZ3 unequal-error test: Rmean20/eR3 and Omean21/eO1 give adjusted upper
  bounds23 and22. Mmean24/eM1 gives23>max(23,22), false; Mmean24.5 makes
  23.5>23 true. Selecting the larger raw temperature before adding its allowance
  would choose22 incorrectly.
- SZ13 separate targets: SATmean16, cooling target14, heating/economizer target18,
  SATerror1 and cooling command100 produces16>15 true. Reusing target18 would
  produce16>19 false. The two measured target columns must remain distinct.
- SZ6 OR discriminator: Rmean20/Mmean14/Omean10 gives separation10>=6 and
  |R−M|6>|O−M|4. Current temperatures20/14/10 give actual OA60%; with minimum
  OA demand0.6m3/s and total1m3/s, target60% and fraction error0 do not fault.
  The published distance branch still makes the OR true. The existing MZ
  fraction-only predicate would be false on exactly these values.
- SZ6 other branch: Rmean20/Mmean18/Omean10 gives2>8 false; current thermal
  OA20% versus target60% differs by40percentage points, exceeding30. Equality
  at30 must not satisfy the strict fraction-error branch.
- SZ14/15 use the same exact3/4→5 construction: cooling entering20/leaving15.5
  with included fan0.5 gives4.5>=4.5 true; heating leaving25.5/entering20
  gives5.5>=5.5 true. Preserve signed residuals and fan placement independently.

## Clock, means, mode and history basis

- A complete300s held mean and a60s poll are distinct controls. On t0,60,120,
  180,240,300 with a constant measurement, an OBA full-window policy first
  admits the300s mean at300; source cadence does not itself settle whether
  startup partial windows should be evaluated. The proposed policy is explicit.
- Two independently averaged roles must not share validity masks. A missing
  RAT observation creates a RAT hole; the valid SAT bank should retain its own
  history. Current missing SAT/RAT still blocks a relevant test even if its old
  mean exists, under the proposed canonical missingness resolution.
- With raw true at0/60/120 and confirmation120s, first confirmation is at120;
  an endpoint true has zero future duration unless another row follows. This is
  the existing OBA confirmation/held-summary interpretation, not a newly quoted
  ASHRAE integration rule.
- A latest served-group mode change at t0 with1800s delay suppresses assessment
  before1800 and expires exactly at1800. A sparse interval crossing1800 needs
  an explicit internal control event if the existing OBA timer policy is reused.
- A test session[0,7200) zeros only mode and alarm delays. It must not create
  sensor samples, eliminate gaps, supply missing commands or prove equipment on.
  At7200 normal delays restore, including an original interval spanning expiry.
- A diagnostic heating→cooling transition is not itself a served-group mode
  change. A supported→supported state transition must not automatically reset
  continuous-true persistence where the condition applies in both states.
- Count changes in the previous3600s, not one wall-clock hour bucket and not
  the maximum number of entries into an individual state. A transition exactly
  at the moving left edge needs the same explicitly frozen endpoint convention
  as canonical FC4 before full vectors are authored.
- Fan off/unknown, unknown command evidence, known other state, structural absence,
  unsupported applicable state and operator suppression need distinct contracts.
  A future missing-data test must not manufacture a source state4/5 solely
  because its normal branch cannot be evaluated.

## Required future discrimination coverage

Each page needs normal/fault/threshold/missing/off/edge/irregular kinds plus
current-versus-mean target/command differences, independent bank holes, exact
fan signs, missing versus structurally absent coils, the SZ cooling-target split,
SZ6 both OR branches and method selection, mode/test sparse expiry, operator
suppression and command-domain qualification. These examples confer no page or
native implementation acceptance before policy and full literal-vector review.
