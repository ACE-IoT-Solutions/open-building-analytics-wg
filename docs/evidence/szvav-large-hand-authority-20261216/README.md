# SZVAV large histories: independent draft hand authority

Status: independently authored draft for separate peer review. No candidate/native
code or output was consulted. This adds18 recipes at two lengths (36 complete envelope
formulas), alongside the prior253 authority. Educational reference screening logic,
not commissioned controls. Original helper code: MIT; original prose: CC BY4.0.

`recipes.json` specifies every binding, scalar input, parameter and independent window.
`expand.py` expands the closed formulas below without interpreting registry expressions
or importing an implementation. Outputs should stay outside the repository. Rule ID
is an external API argument. A recipe ID, length and sample identify a full envelope.

Choose N=2000 or100000. Index i runs0 through N-1. Time is60i Unix seconds; channels
are the recipe scalars at every row. Proof1 and suppression0 are numerical evidence.
All selected banks use300 seconds. Mode=-3600 records an actual prior mode change;
normal mode delay1800 has already expired. Alarm delay1800 never matures a false
predicate. Startup0 is the fixed policy. Disabled test start=-1 and inert duration7200
are explicit defaults. The cut recipe instead enables test start330,duration60.
No zero windows, unavailable structures or supplied states are used.

Physical bindings and allowances come from independent v2 healthy requests.
Nondefault eS/eM (FC08), eM/eO (FC10), and coil allowances (FC14/15) remain explicit;
outdoor nominalAllowanceK agrees with eO. These qualify fixtures, not commissioned
installations. Every other parameter explicitly uses its registry default. The v3
packet overrides older FC06 arithmetic/diagnostics. Full-command threshold99 and
physical maximum100 have distinct meanings.

For i<5 every selected bank is {value:null,ready:false,reason:measurement_warmup}.
For i>=5 its complete trailing window contains five60-second intervals all with
constant x. Ordered unscaled arithmetic sums five x*60 terms and divides by300;
these values give exactly x. Current evidence is finite. No readiness deadline cuts
an interval. FC04 has no banks. Classification is current, independent of bank
readiness: H100,C0,D=E20 gives state1; H=C0,D50,E20 gives2; H0,C100,D100,E20 gives3.
Every row has exactly one matching state, with null state reason. Every selected
rule allows its recipe state. All structural prerequisites and selected roles exist.

Literal ordered arithmetic after bank readiness proves false fault predicates:

| Rule | Healthy false assertion |
|---|---|
| FC02 | 20+3 <min(20-1,10-1), i.e.23<9 false |
| FC03 | 20-3 >max(20+1,10+1), i.e.17>21 false |
| FC04 |0>7 false after continuous known-running hour |
| FC05 |20+1 <=(20-3)+0.5, i.e.21<=17.5 false |
| FC06 | Guard abs(20-12)=8>=6; distance2>6 false; fraction difference0>30 false |
| FC07 |20<20-1 false; H100>=99 true |
| FC08 |abs((20.5-0.5)-20)=0>sqrt(3*3+4*4)=5 false |
| FC09 |20-1 >(20-0.5)+1, i.e.19>20.5 false |
| FC10 |abs(12-12)=0>sqrt(3*3+4*4)=5 false |
| FC11 |20+1 <(20-0.5)-1, i.e.21<18.5 false |
| FC12 |(20-1)-0.5 >=20+3, i.e.18.5>=23 false |
| FC13 |20>20+1 false; C100>=99 true |
| FC14 |20-20 >=sqrt(3*3+4*4)-0.5, i.e.0>=4.5 false |
| FC15 |20-20 >=sqrt(3*3+4*4)+0.5, i.e.0>=5.5 false |

FC06 thermal is exactly100*((18-20)/(12-20))=25; station100*(1/4)=25;
minimum100*(1/4)=25. Measured total4 or derived total(50*8)/100=4 is positive.
All intermediates are finite, MaxCoolSpeed100 and demand1 are eligible. All four
method/total combinations retain MAT and both functional branches. Unselected
methods are not evaluated. No arithmetic or branch diagnostic is masked after
readiness. Before readiness the shared guard is unknown, so current fraction evidence
cannot establish raw. FC07/13 full-command branches are true and cannot mask unknown
temperature branches. All other predicates need their unavailable means before index5.

FC04 has known proof and current classifier from row0: no mean participates in
classification. History therefore starts at row0, the initial baseline adds no
transition, and index60 is the first complete known-running hour. Every later
left-open hour contains zero state changes. This is source history readiness, not
an assumption that elapsed clock alone suffices for arbitrary inputs.

Let K=5 except FC04 K=60. For i<K all three truth arrays contain null; rawReason is
measurement_warmup (transition_history_warmup for FC04). For i>=K all three contain
false, rawReason=null. False/unknown clears confirmation. transitionCount is null for
noncounters; FC04 has null before60 and0 thereafter. Operator suppression is false
throughout. heldSeconds is60 through N-2, then0. State/reason remains known/null.

Every i<N-1 has one observation segment [0,60), with its row state/truth/reason and
active60, covered60 if i>=K else0, fault0. No final-row segment exists. In the cut
recipe only, row5 is [0,30) observation plus [30,60) test_start; row6 is [0,30)
observation plus [30,60) test_end. No events coincide. Means are already ready and
normal mode mature, so all four pieces remain false/covered, contributing30 each.
Segment count=N+1 exceeds N without invented samples or transitions. Other recipes
have N-1 segments. Trace arrays always have N entries. No other control event falls
inside the histories: default mode expiry=-1800 precedes row0 and disabled test has
no events. Alarm, bank and hour readiness do not themselves cut intervals.

Every summary is pass/null: active=60(N-1), covered=60(N-1-K), fault0. Positive
coverage establishes pass under coverageFloor0 despite earlier warmup; no fault,
proof/context/reportability or suppression failure competes. At N2000 active119940,
covered119640 (normal) or116340 (FC04). At N100000 active5999940, covered5999640 or
5996340. Unknown rows=K, false rows=N-K. The final row contributes no duration.

For fresh sample s (integer0..100000), translate timestamps and the mode channel by
delta=86400*s. Translate enabled test start by delta; keep disabled start=-1.
This preserves all relative readiness, prior mode age and control cuts while
changing request bytes. Translate expected timestamps likewise; other answers stay
identical. Each expansion allocates fresh request/channel/expected arrays. Long
sample histories may overlap in time; input uniqueness does not require disjointness.
No original negative disabled marker becomes enabled by translation. Startup, alarm,
window durations, MaxCoolSpeed and all ordinary measurements are not absolute times.

`source-pins.json` identifies consulted authority. `freeze.json` pins the draft bytes;
reproducibility does not establish separate peer approval. Current253 pointer and
all profile/card/schema/kernel/status artifacts remain unchanged. Supplied-state
closure and edge arithmetic beyond these finite recipes remain separate scope.
