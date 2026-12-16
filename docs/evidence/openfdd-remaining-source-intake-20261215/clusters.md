# Remaining-rule semantic clusters

These 57 review clusters partition all62 remaining registry IDs. A shared cluster is an
authoring/review boundary, not permission to share unlike predicates or a candidate kernel.
Each ID retains its own exact SQL, registry, renderer tuner and pandas locators in `contracts/`.
Cases below are required prospective independent exercises, not authored inputs or expected values.
Every ID also needs the seven minimum vector kinds and temporal/parameter controls in README.md.

## coil-response — COIL-PERF

First complete entering/leaving pair per row; heating and cooling are directional and mutually qualified, with explicit no-valve/no-pair assessments.

Handcase minimum: Each temperature-pair precedence collision; missing one member; heating/cooling equality; both valves open; fan status0 versus command1; optional-flow absent versus zero..

Physical/binding gate: Dedicated coil sensors must surround the commanded coil. MAT/SAT, VAV inlet/outlet and zone/SAT are separate physical pair alternatives; preserve percent valves and boolean fan proof.

## filter-baseline — FILTER-LOAD

Equipment-wide DP path wins over fan-effort path. Fan-on p90 flow and within-bin p10 effort are rank quantiles; baseline duration and bounds matter.

Handcase minimum: DP just0/2500 and outside; DP-present-but-invalid versus absent; exact p90 rank ties; two distinct airflow bins; one-hour bin and four-hour baseline boundaries; low flow; no inputs..

Physical/binding gate: DP is across filter, power is fan power and flow belongs to same fan; effort kW/(L/s) is advisory. Do not replace with constant ratio or average baseline.

## sat-reset — RESET-1

Current SAT setpoint is compared with the OAT reset expression; retain SQL sign, run-proof and NULL branches.

Handcase minimum: Exact reset line; either side of RESET_ERR; OAT missing; setpoint missing; proof absent/off/on; timestamp gap..

Physical/binding gate: Actual supply setpoint and BAS intake OAT, not weather dry bulb; source reset slope/defaults are witnesses, not a commissioned reset schedule.

## air-reset — TRIM-1

High duct pressure with low reset requests; own-fan stopped gate and source proof denominator.

Handcase minimum: DUCT_HI and REQUEST_LO equalities; fan status0 overrides command1; both fan signals missing; request missing..

Physical/binding gate: Bind pressure measurement versus setpoint correctly; request count must be system aggregate for that AHU, not a percent signal.

## hydronic-reset — TRIM-3, TRIM-4

Shared request-count screening structure, with opposite hot-water high and chilled-water low predicates; separate fixed proof/startup branches.

Handcase minimum: Each temperature equality and request equality; pump/chiller proof conflicts; resolved-proof fallback; first start; missing request; long gap..

Physical/binding gate: Review separate hot/chilled loops and supply temperature units. Shared cluster permits review reuse, not one sign-switched candidate without per-ID checks.

## free-cooling-opportunity — ECON-7

Web dry bulb/dew point as-of per variable, mechanical-cooling evidence selection, damper threshold and own-fan startup.

Handcase minimum: Web age exactly bound and beyond; conflicting equipment/sidecar weather; each mechanical-proof priority path; damper/cooling equality; all proof absent; cold start..

Physical/binding gate: Weather is passive qualified input with cadence and provenance; dry bulb/dew point must describe same air mass. BAS OAT cannot substitute. No imported ECON1-6 arithmetic.

## minimum-oa — OA-1

Unclamped mixed-air fraction with sensor-separation guard and minimum-OA handling; separate from ECON-4.

Handcase minimum: RAT=OAT; separation equality; MAT outside envelope; minimum0/null/negative/over100; fraction threshold equality; fan startup..

Physical/binding gate: All three sensors must describe one mixing box; damper minimum is source percent. Near-duplicate ECON-4 remains distinct.

## mechanical-oat — MECH-OAT-1

Mechanical cooling under low web OAT; qualified mechanical proof and current web-weather branches.

Handcase minimum: Each compressor/current/power priority; known-off first source; web absent/stale; exact OAT cutoff; optional proof disabled..

Physical/binding gate: Cooling valve is not compressor proof; identify actual compressor/chiller or current/power witness and meteorological source.

## hot-water-weather — HW-OAT-1

Hot-water heat availability/use against mild web weather; retain alternative water-temperature/boiler/pump roles.

Handcase minimum: Each alternative plant role; OAT equality; water threshold equality; absent versus off proof; missing weather..

Physical/binding gate: Review hot-water system identity, actual heating operation, and whether mapped boiler/supply temperature belongs to same loop.

## weather-difference — OAT-METEO

BAS intake OAT against bounded as-of weather; temperature difference, not mixed-air performance.

Handcase minimum: Different per-variable reporting cadence; exact age bound; signed equal tolerance; no BAS sample; no weather; pre-window weather..

Physical/binding gate: Shielding/location, site weather representativeness and time zone/UTC custody; an observed disagreement does not assign sensor blame.

## weather-step — WX-1

BAS OAT consecutive jump threshold scales by max(backward interval/poll,1).

Handcase minimum: First row; backward dt below/equal/above poll; signed jump equality; duplicate timestamp; missing middle value; gap..

Physical/binding gate: Same BAS sensor identity throughout; do not reuse the SV-SPIKE sweep algorithm or invent weather sidecar here.

## cross-mixing — XS-MIX

Fan-qualified MAT outside min/max(OAT,RAT) plus band; explicit no-temperatures and no-proof assessments.

Handcase minimum: Swapped hot/cold envelope endpoints; either band equality; no complete triple; status0/command1; gate disabled..

Physical/binding gate: Co-located same mixing-box sensors; heating/recovery upstream of MAT invalidates physical interpretation and needs review.

## cross-copy — XS-COPY

Five named pair paths; a close moving run must also pass pair-specific damper/temperature or open-coil observability.

Handcase minimum: Constant equal pair; COPY_TOL equality; CHANGE_MIN equality; one valid pair and one absent; closed OA damper; RAT=OAT; both valves absent; interrupted match..

Physical/binding gate: Signal identities and point UUIDs must differ. Same physical sensor aliases are mapping evidence, not independent temperature agreement.

## cross-clipping — XS-CLIP

Role-specific round maxima and sample share, nonflat series and fan-dependent pressure/flow masks.

Handcase minimum: One isolated maximum; all-flat round series; nonround maximum; exact share; 1e-6 tolerance; fan off; each role missing..

Physical/binding gate: CO2 ppm, pressure Pa and airflow L/s each have different round steps. Confirm transmitter range/actual design maximum before diagnosing.

## unoccupied-fan — SCHED-1

Explicit unoccupied labels/numeric status and fan status; optional temperature outside comfort band exempts runtime.

Handcase minimum: All unoccupied encodings; unknown/null occupancy; fan command without status; band endpoints; temperature absent; out-of-band override..

Physical/binding gate: Occupancy semantics and local calendar binding require review; source exempting a temperature sample does not establish legitimate night operation.

## unoccupied-motors — SCHED-MOTOR-OFFHRS

First nonnull motor-proof priority; unoccupied and zone-satisfied fraction all required.

Handcase minimum: Known-off status versus on later command; satisfaction exact threshold with source1e-9 allowance; absent satisfaction; no occupancy; each motor path..

Physical/binding gate: Zone satisfaction is PERCENT, separate from fraction tuner; actual served-zone population and motor-to-zone relationship must be established.

## always-on — SCHED-247

Time-weighted on/proven share with minimum proof >=0.9*max(observed window,24h), then confirmed ON time.

Handcase minimum: Less than one day; exact completeness; unequal on/off durations; unknown holes; source priority conflicts; long gap; threshold equality..

Physical/binding gate: Distinct observed-window, proven, unknown and confirmed-on denominators; site operating calendar determines interpretation, not source threshold alone.

## short-cycling — SHORT-CYCLE

Ever-on preferred proven-status channel, minimum feasible duty cycles, trailing-hour counts and coarse-trend floor.

Handcase minimum: Start at left boundary; unfinished start/end; whole/partial/off duties; exact0.05/0.95; short-on equality; trailing-hour edge; coarse interval with floor below/at threshold..

Physical/binding gate: Duty must be averaged actual run status, never command or max-resampled status. Compressor/boiler provenance and cadence evidence required.

## occupied-temperature — VAV-1

Occupied fixed comfort band; no occupancy source gives raw0; unknown sample differs from explicit unoccupied.

Handcase minimum: No occupancy series; one known occupancy with later unknown; each numeric/string encoding; band endpoints; missing temperature removed before holds..

Physical/binding gate: Zone sensor and actual occupancy/calendar; SQL removal of NULL-temperature rows must be contrasted with other occupied-zone rules.

## unoccupied-setback — VAV-2

Unoccupied temperature/setback predicate; distinct from occupied comfort logic.

Handcase minimum: Occupied/unoccupied/unknown; SETBACK_HI equality; missing occupancy; missing temperature; gap crossing occupancy transition..

Physical/binding gate: Bind zone setback and occupancy evidence; do not replace with a generic comfort score or assume unknown means occupied.

## reheat-warm-oat — VAV-3

Air-on and warm BAS OAT with excessive terminal reheat command.

Handcase minimum: OAT/reheat/flow equalities; own-fan fallback; missing OAT; resolved proof absent; percent representation..

Physical/binding gate: Same terminal reheat valve and terminal flow; source BAS OAT threshold is not weather-sidecar free-cooling eligibility.

## reheat-free-cooling — VAV-6

Cold BAS OAT, reheat command and cooling-mode status with missing-mode default; no VAV-3 fan/flow gate.

Handcase minimum: Cooling mode absent/off/on; OAT equality; valve equality; missing OAT; proof absent..

Physical/binding gate: Review cooling mode provenance. Do not merge with VAV-3 despite shared OAT/reheat roles.

## terminal-open-sustain — VAV-4

Bounded as-of operating mode, air-on/full-open sustained mask followed by separate confirmation.

Handcase minimum: Sustain then confirmation versus max; exact MODE_HOLD_SECONDS; mode never bound versus expired; gap resets both; full-open equality..

Physical/binding gate: Damper POSITION versus command; own terminal flow; operational mode mapping and inherited proof from serving AHU.

## terminal-flow-bias — VAV-5

Fan-qualified appreciable flow with closed damper.

Handcase minimum: Flow/damper equalities; absent/off fan; absent damper; unit changes; source proof denominator..

Physical/binding gate: Measured terminal damper and airflow must share terminal; closed-command evidence alone is not position proof.

## terminal-minimum-flow — VAV-7

Below minimum OR fixed-flow rolling-statistic branches, with minimum periods and airflow-on guards.

Handcase minimum: Each of three branches isolated; minimum absent; low/no flow; roll_n boundary; sample standard deviation equality; gap/poll effects..

Physical/binding gate: Measured flow and terminal minimum-flow setpoint are distinct roles; rolling window/defaults cannot be inferred from another rule.

## terminal-feed-temperature — VAV-AHU-LEAVE

Terminal discharge versus serving-AHU discharge with terminal airflow and fan startup.

Handcase minimum: AHU/terminal temperature difference equality; terminal flow equality; startup first row; missing related-equipment sample..

Physical/binding gate: Serving AHU relationship and synchronized supply-air path mandatory; transit lag and downstream reheat can invalidate comparison.

## reheat-no-rise — VAV-REHEAT

Commanded terminal reheat and insufficient inlet-to-outlet temperature rise; SQL startup differs from pandas.

Handcase minimum: Open/shut valve equality; MIN_RISE equality; optional fan absent; low flow; standing fault at fan start with600s pandas holdoff..

Physical/binding gate: Same terminal coil inlet/outlet, actual reheat command, terminal airflow; retained source rule is retired into COIL-PERF upstream, not silently replaced.

## reheat-leak — VAV-REHEAT-LEAK

Closed terminal reheat with excess inlet-to-outlet rise.

Handcase minimum: Valve equality; EPS_RISE equality; reverse signed delta; missing inlet; low airflow..

Physical/binding gate: Same terminal coil and valve; distinguish solar/duct heat gain from leaking valve and retain source screening limits.

## occupied-co2 — ZONE-CO2-HI

Occupied CO2 threshold; NULL sensor rows remain to break streak and remove coverage.

Handcase minimum: No occupancy; unknown occupancy sample; threshold equality; NULL middle row; last sample; irregular hold..

Physical/binding gate: CO2 ppm and served space identity; threshold is an indicator, not a ventilation-compliance limit.

## occupied-humidity — ZONE-RH

Zone RH preferred; otherwise return RH requires known own fan; occupancy and judged coverage branches.

Handcase minimum: Zone/return both present; return-only with absent/off/on fan; RH endpoint equalities; NULL middle row; no occupancy..

Physical/binding gate: Percent RH, actual zone versus AHU return context and room-specific interpretation; no blanket healthcare applicability.

## occupied-setpoint — ZONE-TEMP-SP

Per-side heat/cool setpoint with effective-setpoint fallback; missing side is unjudged.

Handcase minimum: Each side absent; fallback present; opposing setpoints; exact tolerance; NULL temperature row; unknown occupancy..

Physical/binding gate: Own-zone occupied setpoints, not supply-air setpoint; do not import upstream prose as verified ASHRAE55 source.

## fcu-commanded-coils — FCU-HTG-COIL, FCU-CLG-COIL

Directional coil response with each rule's own open/shut opposing-valve and fan gates.

Handcase minimum: Each command boundary; both open; correct/reversed temperature change; missing opposing command; fan absent/off; source startup behavior..

Physical/binding gate: FCU leaving/zone surrogate sensor placement must be reviewed separately from generic COIL-PERF; paired IDs retain asymmetric predicates/defaults.

## fcu-passing-valves — FCU-VALVE-PASS-HTG, FCU-VALVE-PASS-CLG

Directional thermal response while coil commands are shut; separate heating/cooling signed branches.

Handcase minimum: Both-shut equality; one open; directional delta equality; NULL command; fan proof conflicts..

Physical/binding gate: Same FCU coil/valves and zone/leaving sensor; simultaneous thermal effects and fan heat require physical review.

## fcu-damper-feedback — FCU-DAMPER-POS

Damper command/feedback discrepancy under own gates.

Handcase minimum: Positive and negative discrepancy; equal tolerance; absent command versus absent feedback; fan branches..

Physical/binding gate: Damper command and measured POSITION same actuator, percent scale and same travel direction; not terminal damper opening duration.

## fcu-co2-damper — FCU-CO2-DAMPER

High CO2 with low damper command and fan proof.

Handcase minimum: CO2 and damper equalities; absent sensor; absent fan; command0/100; proof mismatch..

Physical/binding gate: Confirm FCU actually supplies outdoor air and commands the relevant ventilation damper; CO2 threshold is screening.

## fcu-deadband — FCU-DEADBAND

Aggregate direct elapsed deadband comparison; configurable confirmation is not implemented.

Handcase minimum: Heat/cool setpoint difference equality; inverted setpoints; one NULL; unequal durations; nonzero confirmation request refusal..

Physical/binding gate: Own-zone native-Celsius heating/cooling setpoints; no imported nominal dual-deadband from G36 cards.

## fcu-mode-transitions — FCU-MODE-CYCLE

Cumulative active heat/cool transitions; cooling branch wins; idle time excluded; no configurable confirmation.

Handcase minimum: Heat-idle-cool; both valves active; threshold exact; transitions beyond one hour; idle interval must not be held by preceding active sample..

Physical/binding gate: Commands belong to same FCU and analysis window is explicit; not trailing-hour FC4 or SHORT-CYCLE starts.

## fcu-missing-sensor — FCU-SENSOR-NULL

Setpoint-present eligible elapsed time and predominantly NULL mapped zone sensor; no configurable confirmation.

Handcase minimum: Sensor column absent versus all NULL; NULL_FRACTION equality; setpoint holes; irregular durations; nonzero confirmation refusal..

Physical/binding gate: Mapped zone sensor exists but lacks data; runner rewrite when column absent is a distinct contract needing explicit adapter decision.

## chw-low-delta — CHW-1

Low return-minus-supply water delta with ordered physical proof and15min startup.

Handcase minimum: Proof status0 versus later current; current/power/flow equalities; pump percent scaling; supply/return swap; MIN_DT equality; first start..

Physical/binding gate: Water supply/return same loop; physical pump/chiller proof distinct from resolved status; no canonical plant proof inference.

## chw-full-pump — CHW-2, CHW-4

High pump command plus low DP or high flow; preserve different actual comparisons and role units.

Handcase minimum: PUMP_HI equality; DP margin equality; FLOW_HI equality; known-off status override; missing setpoint/flow; command percent..

Physical/binding gate: Same chilled-water loop and pump command; measured DP/setpoint Pa and flow L/s. These are parallel authored predicates, not interchangeable cases.

## chw-supply-band — CHW-3

Supply water outside setpoint band with pump/proof/startup guards.

Handcase minimum: Both signed band endpoints; pump<=0.01 guard; absent versus off proof; startup boundary..

Physical/binding gate: Actual plant supply setpoint and temperature; command representation from source role map, not magnitude guessing.

## chw-no-load — CHW-NOLOAD-1

Chiller/pump running against related-zone/AHU load-satisfied flags; missing both flags is not silent pass.

Handcase minimum: One/both satisfied flags; conflicting flags; all proof absent; all proof off; flag exactly0.5; missing relationship..

Physical/binding gate: Load-satisfaction enrichment and served-building topology must be pinned; supplied flags are not invented from ordinary temperatures.

## cw-optimization — CW-OPT-1

CW temperature below wet-bulb plus approach minus slack, with hydronic startup.

Handcase minimum: Approach/slack equality; wet bulb absent; physical versus resolved proof fallback; startup row count..

Physical/binding gate: Same condenser-water loop and representative outdoor wet bulb; source weather delivery route must be reviewed, not assumed ECON as-of.

## cw-high-approach — CW-APR-1, CW-FAN-1

High CW approach at source tower-fan threshold; separate APPROACH_MAX versus CW_APPROACH+EXCESS limits.

Handcase minimum: Fan0.5 boundary and percent conversion route; each exact approach boundary; wet bulb NULL; proof unknown versus0..

Physical/binding gate: Tower fan and condenser-water sensor same system; percent fan input is converted separately from boolean run proof. Preserve each rule's threshold formula.

## heatpump-cold-discharge — HP-1

Cold discharge relative to zone with compressor proof and startup.

Handcase minimum: Compressor off/unknown/on; current/power alternative; discharge difference equality; fan gate; initial startup..

Physical/binding gate: Confirm heating mode and actual heat-pump compressor/discharge/zone relationship; generic AHU cooling must not be bound here.

## sensor-range — SV-RANGE

Per bound series UUID, role/unit eligibility, role or point-specific hard limits and bounded as-of proof.

Handcase minimum: Two points same role; exact min/max; unsupported unit; per-point override; off-grid proof; proof age boundary; held-silence split..

Physical/binding gate: Sensor-history unit provenance, upstream allowlist and actual role mapping; range fault is not normalized away as missing.

## sensor-flatline — SV-FLATLINE

Elapsed-window spread including crossing held sample, per-role tolerance and bounded silence/proof.

Handcase minimum: Irregular7min samples; elapsed-window crossing; exact tolerance; missing/invalid unit breaks; two UUIDs same role; long silence..

Physical/binding gate: Time window is not arbitrary row count; quantity-specific tolerance and per-series overrides are physically reviewed.

## sensor-spike — SV-SPIKE

Consecutive eligible samples within max silence, per-role step limit and operational proof.

Handcase minimum: Signed step equality; outage jump; same role distinct UUIDs; unit discontinuity; proof as-of expiry..

Physical/binding gate: Point identity and quantity-specific step limits; different from OAT-only WX-1 gap-scaled threshold.

## sensor-stale — SV-STALE

Elapsed silence independent of run proof, including requested trailing end and bound series with no sample.

Handcase minimum: No samples for expected bound UUID; interior/trailing gap; threshold exact; deenergized silence; requested end earlier/later; duplicate roles..

Physical/binding gate: Explicit bound-point inventory and requested-window endpoints required; NULL samples/absent series cannot be guessed from history alone.

## sensor-rate-screen — SV-RATE

SQL two consecutive instantaneous hourly rate exceedances; pandas richer role-profile median/context algorithm differs.

Handcase minimum: Single versus two exceedances; exact rate threshold; irregular poll; gap; changed persistence_min no SQL effect; profile transient case..

Physical/binding gate: Publish a versioned SQL screening contract separately from pandas profiles; no full-parity claim or shared expected timestamps.

## pid-hunting — PID-HUNT-1

Procedural control-output sweep with signal selection, window/sign/variation and eligibility safeguards.

Handcase minimum: Each output role; near-noise versus large oscillation; steady ramp; missing sensors; exact window counts; two outputs with differing verdicts..

Physical/binding gate: Bind actual control outputs with percent representation and source roles; distinguish actuator hunting from state changes or sensor spikes.

## zone-statistics — AVG-ZONE-TEMP

SQL-only nonnull sample arithmetic mean/min/max, no elapsed weighting or fault verdict.

Handcase minimum: Unequal sample spacing; one value; NULL-only/empty equipment; two equipment isolation..

Physical/binding gate: Zone temperature unit Celsius; no implied comfort, occupancy or physical health result.

## zone-comfort-summary — ZONE-COMFORT-PCT

SQL-only elapsed in-band share; inclusive band and filtered nonnull timeline.

Handcase minimum: Inclusive endpoints; unequal durations; NULL intermediate removed; long gap; last sample; zero denominator..

Physical/binding gate: Explicit summary output type, band and observed window; not VAV-1 occupancy-confirmed fault percentage.

## zone-elapsed-summary — FAULT-ELAPSED-HOURS

SQL-only unconfirmed out-of-band sample count plus elapsed fault/coverage on filtered timeline.

Handcase minimum: Out-of-band last sample counts but holds0; unequal durations; band equality; NULL middle removed; gap..

Physical/binding gate: This is a comfort rollup, not a generic accepted fault-mask integrator; preserve actual zone-temperature inputs.

## fan-runtime-summary — FAN-RUNTIME-HOURS

SQL-only command-based runtime and known-command total hours.

Handcase minimum: Command equality; NULL command interval; status0 with command1; last sample; long gap..

Physical/binding gate: Boolean fan command is commanded runtime, not measured fan status or proven operation.

## monthly-energy-utility — UTIL-MONTHLY

SQL-only UTC bill-month comparison, energy before power integration and fixed720h per failed bill.

Handcase minimum: Month-crossing hold; direct energy versus simultaneous power; no BAS month; utility zero/negative/duplicate periods; threshold equality..

Physical/binding gate: kWh/kW source convention is not joules/watts canonical SI; billing period and meter boundary must match.720h is a proxy, never elapsed fault duration.

## interval-energy-utility — UTIL-INTERVAL

SQL-only exact timestamp join, energy before power integration, mean absolute error and single720h proxy.

Handcase minimum: Offset timestamp no join; zero utility rows; BAS missing interval; direct energy preferred; irregular dt; MAE equality..

Physical/binding gate: Interval kWh aligned to same meter boundary/time convention; no rolling MAE window exists in the literal aggregate despite title.720h is not measured duration.
