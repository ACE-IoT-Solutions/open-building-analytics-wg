# C5 VPACC source-contract proposal

This is a source-intake and policy-review checkpoint only. No new schema,
card, normative expected array, fault kernel or capability is authored. No
candidate FDD engine, AST evaluator or statistical training routine was executed.
The W5 terminal fixed-band illustration is original teaching content and supplies
no VPACC limits, fitted baseline, oracle or validation evidence.

## Governing edition and follow-up

The workplan C5 names **NISTIR6964 §4**, January2003, as the governing source:
[report](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6964.pdf), SHA256
`893de0846778d30289f66988c6b73a1e5cc2c51c83ad1b161c0d49545b96f550`.
It develops and tests three monitored error signals for single-duct,
pressure-independent throttling VAV boxes with reheat.

**NISTIR6994 §2.2**, April2003, is a follow-up field-test witness:
[report](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6994.pdf), SHA256
`85749e94bf25a2a08b2e30875a8ea5c438ebbd2aae2eb9bb430bdbea4dc5da89`.
It adds an absolute-airflow-error channel and specifies field alarm-count/reset
behavior. Its numerical or signal-definition changes must not silently replace
6964's profile. Parent instruction explicitly preserves the governing edition.
Neither edition establishes a universally transferable trained baseline.

## The three planned cards and physical bindings

| Planned card | Governing process error x | Required current inputs |
|---|---|---|
|vpacc.airflow|measured terminal airflow minus active terminal airflow setpoint|own box airflow and active setpoint; occupancy|
|vpacc.zone-temperature|piecewise zone error outside heating/cooling targets|zone temperature, own active heating and cooling setpoints; occupancy|
|vpacc.reheat-differential|downstream minus upstream reheat air temperature when commanded shut; otherwise error0 in method equation|qualified entering/leaving air stations, reheat command, occupancy|

Use canonical m3/s for flow and K for temperature differences, with absolute
input temperatures consistently converted before subtraction. Normalization is
by the error's commissioned distribution, **not by airflow setpoint**. A zero
flow setpoint does not itself create a divide-by-zero condition in this method.

The entering reference may be a specifically serving AHU's supply air if the
binding/provenance explicitly uses the report's approximation. It is not any
nearby AHU or an unqualified supply point. Account for duct/fan gain in the
commissioned baseline. Do not automatically rename MAT/SAT as reheat coil ports.
The command is terminal reheat command, not feedback position or AHU heating.
No discharge sensor means that the reheat-differential channel is unavailable;
it does not prevent the remaining two channels from existing.

Pressure-dependent boxes without active airflow setpoints cannot run the flow
card. A dual-duct adaptation needs separately bound hot/cold streams and is a
separate configuration, not a single averaged flow. Follow-up6994 also suppresses
the cold-zone channel for equipment without usable reheat, because undercooling
need not indicate an equipment fault there. These are explicit equipment profiles.

Current role inventory needs review for an exact **terminal airflow setpoint**,
qualified entering/discharge references and occupancy. Existing generic zone
setpoints and terminal flow names may be reused only with their exact scopes.
A state named occupied must be bound explicitly; no business-hours/UTC inference.

## Normalization and CUSUM methods

For each error signal, require commissioned mean mu and positive standard
deviation sigma. Normalized z=(x−mu)/sigma is dimensionless. The error's unit
must agree with its mean and sigma; temperature means are differences, so unit
conversion must not apply a Celsius/Fahrenheit offset to them.

6964 §4.1.1, printed55–56, equations1–3 defines:

- Upper magnitude S=max(0,Sprevious+z−k).
- Lower magnitude T=max(0,Tprevious−z−k), with T nonnegative.
- Strict alarm when S>hS or T>hT; the introductory equation uses common h.

6994 §2.2.2 uses signed lower Tnegative=min(0,TnegativePrevious+z+k) and
compares Tnegative<−hT. This is algebraically the same lower chart under
Tnegative=−Tmagnitude. Preserve the diagnostic representation explicitly; do
not claim the two published symbols contain identical values.

The current OBA `cusum(x,k,h)` contract uses the signed representation,
strict thresholds and sample-based updates, and resets on missing input.
Its state does not automatically reset at an alarm. It can express the common
symmetric-limit Boolean after normalization, but occupancy, warmup, statistical
configuration, reheat reset and optional alarm-event reset still need explicit
stage contracts. Do not change the existing operator's meaning implicitly.
CUSUM is not a rolling mean and must not accumulate held durations or be
updated by synthetic timer events that do not represent new observations.
No G36 mode-delay/test-mode stage or extra30minute confirmation is implied by
VPACC; adding one would create an explicitly different operational variant.

## Training and numerical examples are not universal defaults

6964 §4.1.5 calls for normal-operation data to select normal variation and
fault data to establish alarm-limit ranges. Its laboratory study used four
controllers sampled once/minute during occupied portions of eight days
(§4.2.2). Those measured statistics describe that data, not every VAV size,
control strategy or site. Sections4.3/4.4 use simulation/emulation campaigns;
training length and estimator definitions are not one mandatory universal window.

Table4.2 on printed62 has metric/IP inconsistencies visible in the actual PDF:
flow sigma0.002m3/s is paired with5CFM; temperature error mean/sigma0.026°C
with0.1°F; reheat differential mean0.044°C with0.8°F and sigma0.038°C with0.7°F.
Record the literal source values if discussing the experiment, but do not
silently repair them or adopt them as production commissioning defaults.
No rounded unit pairing overrides a typed, explicitly supplied SI baseline.

6964 Figure4.1's k0.5/h5 is a synthetic control-chart demonstration. Its
laboratory charts use k3. Table4.3 reports experiment-specific successful
alarm-limit ranges, not universally recommended h values. Follow-up6994
uses k3/h900 at one-minute sampling; its SITE-1 zone example uses h180 at
five-minute sampling and trained zone-error mean0.34K/sigma1K from one month
of site data. These are named study configurations, not interchangeable defaults.

Initial C5 cards should require a frozen commissioned baseline/configuration
with units, channel, cadence, training interval/data identity, method and source.
No online fitting against the same assessment data, silent sigma floor, sample
versus population standard-deviation choice or automatic transfer across boxes.
A separate fit helper would require its own reviewed estimator/data-quality
contract. Until then, examples can use explicitly original convenient mu/sigma.

## Exact edition and internal-source differences

6964 §4.1.3 prints the below-heating-target zone error as **HSP−Tzone**,
which is positive. Follow-up6994 Eq5c prints **Tzone−HSP**, negative.
Both use Tzone−CSP above the cooling target and0 in the interior deadband.
Equality at either setpoint is not explicitly assigned by the strict printed
piecewise branches; continuity yields0 as a reasonable explicit OBA resolution.
Inverted or missing setpoints need a separate input-quality policy.

Do not silently correct the6964 sign while citing it alone. Its later negative
chart results and the6994 signed formula warrant a source-qualified choice:
either faithful printed6964, or an explicitly documented correction/follow-up
variant approved before vectors. The difference is observable on a cold-zone
example; it is not just the lower-chart display sign mapping above.

6964's reheat method equation returns error0 for nonzero heating command;
its laboratory worked narrative (printed65) explicitly resets the differential
error and its CUSUM when reheat is not fully closed. Normalizing0 and continuing
a nonzero trained mean is different from resetting the accumulator. Choose and
label the worked-example reset interpretation or preserve a separate literal-
equation variant; never silently use a1% command tolerance as exact source0.

6994 explicitly adds abs(measured−setpoint) with its own trained mean/sigma and
one positive CUSUM. It is an edition variant, not an unnamed fourth planned card
or a replacement for signed airflow. It must not be folded into the initial
three-card6964 completion count without an explicit variant decision.

## Occupancy, cadence, reset and event semantics

Both reports calculate errors/CUSUM only when occupied; unoccupied periods and
the first occupied hour clear the CUSUMs to0 and perform no evaluation. Merely
masking Boolean output while carrying sums over an unoccupied night is wrong.
A restart while already occupied needs an explicit history/onset policy; the
sources do not give a typed API seed contract. No separate600s fan-start holdoff
or AHU-fan gate is specified in the governing VPACC formulas.

Sample cadence is part of baseline and limits. At twice the samples per hour,
an unchanged k/h alarms faster in wall-clock time. Initial cards should bind a
fixed assessment cadence and fail closed on an incompatible/ambiguous grid,
rather than silently apply dt weights or invent resampled observations. Fixed
60s examples are appropriate but not proof that all other cadences are invalid.

6964 presents peak charts/limit ranges and does not generally specify reset
on every threshold alarm. Follow-up6994 explicitly resets a crossing CUSUM to0
and counts repeat alarm events. These need distinct versioned options. A
crossing event, a continuously above-limit condition and held-time fault
coverage are different outputs. Preserve both accumulated diagnostics and
explicit event counts; do not fabricate physical fault hours from event counts.

Missing/nonfinite sensors, invalid sigma, invalid baseline, unknown occupancy,
clock gaps/duplicates and assessment restarts have no complete typed contract
in the reports. Proposed OBA policies are in policy-questions.json and require
independent review before any expected arrays. There is no permission to replace
a missing error with0 or to call unoccupied/first-hour exclusion a healthy result.

## Secondary witnesses and limits

`secondary-pins.json` re-fetches six immutable Open Control Library source files
at c2bf33182b57f0e8cfbb968da670085b017ba30c. VAV-0007/0008/0009 implement
related airflow/zone/reheat chart structures. Their own cards disclose house
choices: airflow sigma2.36L/s and h20, zone k0.5/h5 and a documented example sigma floor,
reheat h100/1% arming threshold and reset on reheat. These are not governing6964
or universal6994 defaults. Their fan-running preconditions, initialization delay
and continuous-above-limit outputs also need an explicit crosswalk. No graph,
vector or source code is copied or executed for this intake. Secondary severity,
energy-saving percentages and emissions estimates are not adopted as NIST claims.

The sibling s223-fdd source at f2acd826d8af47e194582722e8645c7917b9ea66
provides scoped semantic property/unit/series structure. Targeted inspection
found no VPACC/CUSUM module there; it is not a numerical VPACC authority.
Preserve secondary attribution if any code is later reused, and do not send
maintainer outreach or mutate sibling repositories as part of this proposal.

## Proposed profile names and acceptance boundary

Use a new explicit `nist-vpacc-6964-v1` contract once its sign/reset/commissioning
choices are reviewed; any6994absolute-channel/alarm-reset extension needs a
separately identified variant such as `nist-vpacc-6994-v1`. These names are
proposals, not registered discriminators. Do not modify existing0.2 canonical
behavior or immutable Open-FDD source profiles to implement this family.

Next acceptance is independent source/policy review of this checkpoint. Full
seven-kind hand oracles and source-qualified worked charts follow that review,
then independent arithmetic review before native kernels. LBNL fan-powered
terminal observations may illustrate measured signals only after configuration
qualification: fan heat and terminal topology differ from the studied throttling
boxes. No dataset label or W5 illustration establishes a VPACC verdict.

The normal-distribution CUSUM illustrations in both reports cite Ryan2000, a
third-party book. Public access to the NIST report does not establish reuse
permission for that borrowed figure. Original authored charts should use the
hand examples in this checkpoint rather than tracing its random-data plot.
