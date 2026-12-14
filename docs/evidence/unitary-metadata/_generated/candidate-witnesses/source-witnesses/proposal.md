# C7 public-source contract intake

Status: policy-review proposal only. No cards, capabilities, fault kernels or
normative expected arrays are added. The existing canonical G36 and Open-FDD
contracts and expectations are unchanged. All prose below is original summary;
the ASHRAE PDFs, page renders and extracted text remain outside the repository.

## Primary source identity and count

- [Addendum e to G36-2024](https://www.ashrae.org/file%20library/technical%20resources/standards%20and%20guidelines/standards%20addenda/g36_2024_e_20260916.pdf),
  approved 2026-09-16, SHA256
  `96416a4c9bfa6654b7b13d5369814a165a6d25a3b1d26c24a9ae471143a3f379`.
  Printed pages1–5, physical PDF pages3–7 amend FCU §5.22.6.
- [Addendum p to G36-2021](https://www.ashrae.org/file%20library/technical%20resources/standards%20and%20guidelines/standards%20addenda/g36_2021_p_20240229.pdf),
  approved 2024-02-29, SHA256
  `4f85b9cf96234af2ddf65ee4c223feec6a19701edcf36b5af94819d7a08189f8`.
  Printed pages18–27, physical PDF pages20–29 amend SZVAV §5.18.13.

The Addendum e body heading on printed page1 names the2021 edition, while its
cover/footer and official document identity name2024. Preserve this internal
label inconsistency as source evidence; do not silently invent a different PDF.

The FCU family has five numbered conditions. The SZVAV family has **14 active
conditions, FC2–FC15**. Its FC1 slot is explicitly unused because a static-pressure
setpoint is unavailable; do not create an implemented SZ FC1 or count its unused
slot as a rule. Equipment omissions can reduce the actual assessed set further.
The source keeps MZ numbering for the other14. Public-addendum evidence supports
these specified clauses, not a claim of complete licensed-guideline compliance
or ASHRAE approval.

## Redline reading matters

Read final inserted text and ignore struck-out former clauses. For FCU, the old
state-by-state list on printed page5 is deleted. Table5.22.6.5 is the surviving
applicability authority. Consequently FC1 covers states1–4 including deadband;
FC4/5 are not restricted to cooling-only/heating-only equipment: they require
the corresponding coil and a RAT sensor.

The deleted list calls FC5 a temperature drop across inactive heating. Its
surviving table describes a rise. Explain the physical meaning as excess heating
across a commanded-inactive heating path, with the equation direction governed
by the final redline comparator, not that deleted wording. Final FC4 uses signed
RATmean−SATmean and subtracts included fan heat on the right. The FC5 equation
contains the old/new relation glyphs adjacent in extracted text; the physical
page must govern their interpretation. A second agent independently confirmed the final signs, outside-radical fan
terms, comparator and deleted-list interpretation; its narrowly scoped receipt
is redline-peer.json. This is not a full policy or vector review.

For SZ, Addendum p explicitly corrects FC3 and FC9, distinguishes the heating/
economizer target from the cooling target, adds an airflow-station option for
FC6 and amends FC14's fan correction. Text extraction concatenates changed
numbering and signs; formulas in the companion inventory are final-reading
proposals rather than a transcription of both deleted and inserted text.

## FCU contract

Use current heating/cooling **commands**, each0–100%; never feedback position
or a terminal reheat point. Diagnostic states are heating(H>0,C=0), deadband
(H=0,C=0), cooling(H=0,C>0), and other when no normal condition matches. Missing
or invalid command evidence must remain unknown input, distinct from a known
other state. This is an explicit OBA input-quality choice for policy review.
A physically absent coil needs an explicit structural binding, not a fabricated
measured zero or a missing-sensor fallback.

SAT and RAT refer to this FCU's supply and return air. RAT is optional
structurally; it is not automatically zone temperature. SATsp is the FCU's
current supply target. Its command/state signals and target are current; only
SAT/RAT are independently averaged. The source specifies300s means sampled at
60s, independently adjustable by point; it does not require a sampled mean of
commands or targets. Previous-hour state transitions use a3600s moving window.

The surviving table, printed pages4–5, supplies:

| FC | Predicate proposal | States / structural condition |
|---|---|---|
|1|transitionCount > maximum|1,2,3,4|
|2|SATmean < currentSATsp−SATerror AND currentH >=99|1, heating coil|
|3|SATmean > currentSATsp+SATerror AND currentC >=99|3, cooling coil|
|4|RATmean−SATmean >= sqrt(RATerror²+SATerror²)−includedFanRise|2, cooling coil and RAT|
|5|SATmean−RATmean >= sqrt(RATerror²+SATerror²)+includedFanRise|2, heating coil and RAT|

Printed page3 defaults are fan rise0.5K, SAT/RAT allowances1K each,
transition maximum7, mode suppression1800s, confirmation1800s and test mode
7200s. The addendum gives metric0.5°C alongside rounded1°F; use the published
metric value rather than interpreting1°F as an exact conversion. Defaults and
units must be bound to this family; do not inherit current MZ fan-rise1K.

Sensor placement assumes SAT downstream and RAT upstream of the supply fan.
An included correction needs documented sensor geometry. Outside-pair correction0
is an explicit binding choice; no invented negative physical fan-rise parameter.
The fan rise remains nonnegative; equation direction carries its sign.

## SZVAV contract

The command-derived state table on printed page18 has heating at minimum OA,
free cooling with the OA command strictly inside(minimum,100), mechanical with
100% OA, mechanical at minimum OA, and other. Heating/cooling commands are
current0–100%; the OA endpoint is a current controller signal, not necessarily a
constant. This matches the existing common-OA topology concept, not the return-
damper topology. Preserve explicit dynamic endpoint binding and ambiguity policy.

The published SATsp controls heating/economizer, while **SATsp-C** controls the
cooling coil. They can be different simultaneously. FC13 must read the latter;
FC7/9/11 read the former. Never silently bind both to the current generic target.
SAT/MAT/RAT/OAT and qualified coil-station temperatures have independent300s
means/60s sampling; targets and coil commands are current. A separate cooling-
setpoint role or equally explicit typed binding is needed before cards.

| FC | Predicate proposal | States |
|---|---|---|
|2|Mmean+eM < min(Rmean−eR,Omean−eO)|1–5|
|3|Mmean−eM > max(Rmean+eR,Omean+eO)|1–5|
|4|transitionCount > maximum|1–5|
|5|Smean+eS <= Mmean−eM+fanRise|1|
|6|abs(Rmean−Omean)>=minimumSeparation AND (abs(Rmean−Mmean)>abs(Omean−Mmean) OR abs(actualOAPercent−minimumOAPercent)>flowError)|1,4|
|7|Smean < currentSATsp−eS AND currentH>=99|1|
|8|abs(Smean−fanRise−Mmean)>sqrt(eS²+eM²)|2|
|9|Omean−eO > currentSATsp−fanRise+eS|2|
|10|abs(Mmean−Omean)>sqrt(eM²+eO²)|3|
|11|Omean+eO < currentSATsp−fanRise−eS|3|
|12|Smean−eS−fanRise >= Mmean+eM|2,3,4|
|13|Smean > currentCoolingSATsp+eS AND currentC>=99|3,4|
|14|coolingEnteringMean−coolingLeavingMean >= sqrt(eEntering²+eLeaving²)−includedFanRise|1,2|
|15|heatingLeavingMean−heatingEnteringMean >= sqrt(eEntering²+eLeaving²)+includedFanRise|2,3,4|

FC2/3/5/8/10/12 are omitted if MAT is structurally absent, and FC7 if no
heating coil. Coil-specific FC14/15 also need a real corresponding path and
qualified station pair; no automatic MAT/SAT alias. Source wording allows those
stations to be MAT/SAT only when physical binding establishes their roles.

Printed page21 specifies fan rise0.5K, separation6K, SAT/RAT errors1K,
MAT3K, outdoor error1K local or3K shared, flow error30percentage points,
transition maximum7, mode/confirmation1800s and test7200s. Dedicated coil
sensor errors are installation-specific, or inherit the actual bound MAT/SAT
allowance. Do not call1K a universally published dedicated-sensor default.

FC6 is a material variant of the existing canonical thermal-only FC6: its OR
branch compares averaged distances to MAT, and its percentage path explicitly
allows either a temperature-derived ratio or measured outdoor flow. The ratio
uses current temperatures. Current total fan flow Vps may be derived from
current fan speed, scheduled design cooling airflow and MaxCoolSpeed; the
minimum fraction uses active minimum-OA demand divided by that same Vps.
A station method must be explicit and cannot silently become fallback for a
missing thermal role. Resolve behavior for zero denominator, zero MaxCoolSpeed,
invalid flow, incomplete OR operands and unavailable MAT before vectors. Existing
canonical no-epsilon/unclamped choices can be proposed, but are OBA policies,
not a statement that the addendum specifies every numerical edge.

## Shared timing and compatibility proposal

Both sources suspend evaluation while equipment is off and after any served
zone group's actual mode change. These are zone-group modes, not diagnostic
states. Test mode zeros mode/confirmation delays only, with bounded expiry.
Published defaults are not published API ranges: reuse of the current7200s
commissioning cap, nonnegative0–20K example allowances or other safety/work
bounds requires an explicitly labeled OBA choice; do not attribute those bounds
to these source tables.
Per-condition operator suppression is separate from test mode and equipment off.
Reported conditions are Level3 alarms with possible diagnoses, not guaranteed
root-cause identifications. No startup holdoff is specified here; proposed
startup0 preserves that distinction.

Reuse current canonical elapsed-time banks, full-window readiness, per-role
holes, original/current input requirements, strict missingness, bounded gaps,
confirmation, mode/test event expansion and summary conventions only as explicit
OBA operational resolutions. The source's60s sampling is a separately adjustable
point cadence; the current engine accepts irregular held observations. Decide
whether initial C7 cards require caller-provided60s observations or introduce an
explicit sampling stage. Do not imply current arbitrary-cadence fold implements
an unspecified resampling schedule automatically.

Additional policy review is required for per-condition suppression state,
operation-proof binding, unknown versus known-other classifications, source-
independent coil absence, state-history treatment while proof is off/unknown,
strict current command domain and derived-flow eligibility. Existing canonical
cards/semantics are not changed to answer these C7 questions.

## Structural implementation witness and limits

`lbnl-pins.json` independently re-fetches four files at Buildings13.0.1 commit
3a4069890867437c9d23780f289de1d01d68d442. FCU Controller exposes own supply
temperature/setpoint and separate heating/cooling coil commands. Its yFan/yCooCoi/
yHeaCoi outputs are bounded0–1, whereas the addendum commands are0–100%;
a documented fraction-to-percent adapter is needed, not a direct numeric alias.
SZ SupplyTemperature
exposes distinct TSupHeaEcoSet and TSupCooSet, confirming why one setpoint alias
is insufficient. These controllers are qualified structural witnesses. The
inspected directories do not establish implementation of the2026 FCU AFDD
amendment; no claim of source-predicate or full-library numerical parity follows.
No LBNL code or ASHRAE figure is copied into this evidence directory.
