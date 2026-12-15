# Supply air too cold in heating state

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

Status: reviewed for source interpretation and all65 hand-derived cases by an independent agent.
Python, Rust/WASM and SQL implementations pass their focused native cases; canonical reports and CI remain pending.
This is educational screening logic, not commissioned controls or a compliance determination.

## Detection and purpose

In diagnostic heating state1, compare the independent supply-air and mixed-air means after their
sensor allowances and the declared supply-fan heat correction. A supply reading below the
resulting tolerant baseline can indicate poor heating delivery, unwanted cooling or inconsistent
measurements. It cannot identify the failed component or calculate energy savings by itself.

The published comparison is inclusive:

`\bar T_sa + epsilon_sa <= \bar T_ma - epsilon_ma + DeltaT_sf`

With the default allowances, SAT17°C and MAT20°C give18<=18: equality IS a fault. SAT17.001°C
instead gives18.001<=18, false. This differs deliberately from the strict FC02/FC03 comparisons.

## Applicability and binding

Use the multi-zone VAV AHU condition only when independently supplied `operating_state` is1.
The input binding/classifier boundary must establish the actual topology, current coil commands
and any dynamic damper endpoints. This rule does not derive state or infer it from temperatures.
Known states2–5 are excluded; missing, nonfinite, fractional or nonmember states are unknown.
Zone-group operating mode and diagnostic AHU state are different concepts and inputs.

| Required role | Unit | Binding requirement |
|---|---|---|
| discharge_air_temperature | °C | Own AHU supply/discharge measurement, with actual placement recorded |
| mixed_air_temperature | °C | Representative bulk mixed-air measurement before conditioning |
| operating_state | 1 | Supplied diagnostic integer1–5 from the explicit binding boundary |
| supply_fan_operating_status | 1 | Authoritative run proof; running strictly above0.05 |
| zone_group_mode_last_changed_at | UTC Unix seconds | Latest actual mode change across every served zone group |

`discharge_air_temperature` preserves the exact pinned own-equipment Open-FDD role. It is not a
terminal-unit sensor and not the propagated `air_handling_unit_discharge_air_temperature` role.
Brick's generic discharge-temperature class establishes sensor meaning, not the installation's
measurement path. Record equipment association, sensor location, units and time alignment.

The public FC5 row explicitly omits the condition when MAT is unavailable. A missing MAT sample
is unknown evidence, not a structural declaration that no MAT sensor exists. Do not infer heating
coil absence from a missing valve point either. In the explicit derived classifier an absent
heating coil substitutes H=0 and cannot satisfy state1; a supplied state must reflect the same
installation facts. This card adds no independent automatic coil-absence heuristic.

## Fan heat and the sensor path

The public multi-zone equations assume SAT downstream of the supply fan. The FC5 fan rise is a
POSITIVE term on the right-hand side; with default1K it shifts the MAT baseline upward. It is not
an absolute value of a coil difference and has no root-sum-square term.

Document whether the supply fan is between the actual MAT and SAT measurement locations. Use
the published1K default for that stated path unless measured/configured rise is justified. The0
setting is an explicit OBA commissioning resolution, used only for a documented outside-pair fan. Never introduce a hidden negative
correction or infer placement from sensor magnitudes. Other heat sources and poor mixing can
invalidate the simple baseline, so investigate their locations before treating the result as a
mechanical diagnosis. This is a placement requirement, not a claim that every AHU has one layout.

## Symbols and defaults

| Symbol | Meaning | Unit |
|---|---|---|
| T_sa mean | Independent own-AHU supply-air mean | °C |
| T_ma mean | Independent mixed-air mean | °C |
| epsilon_sa | Allowance added to the supply-air mean | K |
| epsilon_ma | Allowance subtracted from the mixed-air mean | K |
| DeltaT_sf | Positive fan rise for the declared MAT-to-SAT path | K |

| Parameter | Default | API range | Unit | Default source |
|---|---:|---|---|---|
| supplyAirError | 1 | 0–20 | K | g36-2018-u |
| mixedAirError | 3 | 0–20 | K | g36-2018-u |
| supplyFanTemperatureRise | 1 | 0–10 | K | g36-2018-u |
| supplyAirSmoothingSeconds | 300 | 0–86400 | s | g36-2018-u |
| mixedAirSmoothingSeconds | 300 | 0–86400 | s | g36-2018-u |
| confirmationSeconds | 1800 | 0–86400 | s | g36-2018-u |
| holdoffSeconds | 0 | 0–86400 | s | oba-original |
| maxGapSeconds | 3600 | 1–86400 | s | oba-original |
| coverageFloor | 0 | 0–1 | 1 | oba-original |
| modeDelaySeconds | 1800 | 0–86400 | s | g36-2018-u |
| testModeStartedAt | -1 disabled | -1–4102444800 | s | oba-original |
| testModeDurationSeconds | 7200 | 1–7200 | s | g36-2018-u |

API ranges are original educational validation limits, not published commissioning limits.
The source describes one-minute sampling and independently adjustable measurement averaging.
Sensor error and fan rise are temperature DIFFERENCES; do not apply an absolute-Celsius offset
when converting their units. Larger sensor allowances reduce sensitivity. Longer delays can
reject transients but also hide intermittent problems.

## Processing, missing evidence and time

Each measurement uses its own complete held-forward window. For positive W, the mean at t covers
[t−W,t); the current zero-duration observation carries no weight. W=0 uses the current value.
A null current sensor still blocks raw even if its past-window mean is known diagnostically.
Its forward interval creates a hole only in that sensor's window. Missing state or mode evidence
does not erase otherwise valid temperature histories. Different windows compare different histories.

Fan false/unknown and oversized original gaps reset measurement banks, activation and confirmation.
Startup activation begins with fan proof, even in a known unsupported state. State changes do not
restart that timer. Unsupported/unknown states suppress raw and clear confirmation while the
measurement windows continue. Known unsupported intervals contribute no active/covered/fault time;
unknown-state running intervals remain active but uncovered. Zero-duration last rows add no time.

Mode suppression follows the latest REAL change across EVERY served zone group; first observation
is not an invented change. Missing any required group history means missing aggregate evidence.
Suppress while now−changed<modeDelaySeconds; equality releases it. Future mode claims are missing
at the original observation and stay missing when copied into held control events.

Commissioning is active on[start,start+duration), capped at7200s. It temporarily bypasses only
mode suppression and confirmation. It cannot bypass state applicability, fan proof, missing inputs,
startup holdoff, measurement warmup, gaps or coverage. Expiry restores ordinary confirmation using
the unbroken raw-true streak. Unknown/false raw still clears that streak during a test.

Known test start/expiry and valid mode-expiry events split eligible original held intervals.
No event bridges an oversized gap. Startup/ordinary confirmation deadlines alone do not create
observations. Original sample series and expanded duration timelines must remain distinct.

## Worked example

The `fault` vector shortens both windows to0 and confirmation to120s. All rows have fan1,
state1 and historical mode timestamp0. SAT10+1=11<=MAT20−3+1=18 throughout.

| Relative seconds | Raw | Confirmed | Forward contribution |
|---:|---|---|---|
| 0 | true | false | 60active/covered,0fault |
| 60 | true | false | 60active/covered,0fault |
| 120 | true | true | 60active/covered/fault |
| 180 | true | true | Final row contributes0 |

Totals: active180s, covered180s, fault60s. No earlier interval becomes fault time retroactively.
With unmodified defaults, complete300s means first become ready at300;1800s confirmation then
qualifies2100. Through final2400: active2400, covered2100, fault300. These are hand derivations,
not results from a newly written native predicate.

The dynamic-SAT example uses10/14/18/22°C with a120s SAT window. Its means at120/180 are12/16,
so13/17<=18, true. CurrentSAT22 at180 would be healthy, making this a real mean-versus-current
counterexample. The mixed-air counterpart holds SAT17 while MAT20/16/20/24 has120s means18/18;
RHS16 makes both false although current MAT20/24 would incorrectly fault.

## Figures, limitations and next checks

Original equipment highlight/text data marks MAT, own-AHU SAT, fan proof and supplied state.
Logic graph data comes from the independently authored typed expression. Timing data is the
literal worked vector. Shared portal sensor anchors/rendering remain an integration task; data
files alone do not establish a finished page. No ASHRAE artwork or table text is reproduced.

- Stratified MAT or misplaced SAT can make a valid unit look inconsistent.
- Wrong sensor association, units, timestamps or stale state can imitate a fault.
- Different averaging windows and physical warmup can expose transient mismatch.
- An undeclared heat source or wrong fan correction can invalidate the assumed path.

First compare both sensors with independent calibrated measurements. Check averaging coverage and
locations, then verify state1 at the binding/classifier boundary and the actual fan position/rise.
After establishing those facts, inspect heating delivery, actuators and unwanted cooling. Do not
claim a bad sensor, stuck valve or quantified waste from this predicate alone.

## Variants and provenance

The exact Open-FDD pin uses the same inclusive algebra but current measurements and an explicit
heating-command threshold, rather than this supplied state1 gate and independent300s means.
Its FC5 registry ships sensor allowances0.638888889K, fan rise0.305555556K, heating-command threshold
1percent and600s confirmation. Saved upstream parameters and fallback policies remain that
variant's responsibility; they do not replace this card's published SI defaults.

Sources: public Addendum p, PDFpage11/printedpage9, corroborates the inclusive comparison and
sensor-placement note. Public Addendum u, §5.16.14.5–.9 and .11/.14/.15; pinned Open-FDD math, SQL, cookbook and
registry at16b34032255f76fc4ff527c094c1b63f6f7085bd; pinned LBNL MovingAverage/TrueDelay only as
operator context. Exact hashes/locators and the fan-placement check are in the isolated
[draft receipt](../../../docs/evidence/fc05-draft-review.md).

All65 cases are original synthetic hand examples written before any new OBA FC05 implementation.
Python, Rust and SQL have native implementations; R, Axon and CDL remain unimplemented.
No attributed LBNL dataset illustration has been supplied. The selected simulated SD-AHU
archive has an unresolved source-identity issue documented in the
[source-integrity audit](../../../docs/evidence/lbnl-sdahu-source-integrity.md); this does not establish a problem with all LBNL datasets.
No claim covers all15 conditions; focused native checks do not establish full CI acceptance.
Independent agent source/vector review is recorded; integration, native verification and the
attributed dataset illustration remain outstanding. A future dataset example must preserve its
provider's actual provenance, including simulation when applicable.
