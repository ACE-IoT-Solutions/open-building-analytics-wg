# Closed outdoor damper temperature screen: an attributed SQL screen

This temperature screen considers an outdoor damper commanded near closed while mixed air remains close to outdoor air. That relationship can motivate a leakage or binding investigation; outdoor and mixed temperatures can also coincide for other reasons.

## Source and physical inputs

The primary algorithm is `sql/fdd/postgres/rules/dmp1_oa_damper_leak.sql` at Open-FDD commit
`16b34032255f76fc4ff527c094c1b63f6f7085bd`, SHA256
`708023ed07331da77878f5043e91a388dbd00358e7cbe05ab31ff8e346715d36`. The full original renderer, tuning catalog,
runtime defaults and pandas paths are pinned in the preceding contract evidence.
This is original explanatory content, not copied ASHRAE text or a general
Guideline 36 compliance claim.

Bind these required own-AHU source columns: outdoor_air_intake_damper_position_command, outdoor_air_intake_temperature, mixed_air_temperature.
Optional columns are supply_fan_operating_status, supply_fan_command, operating_status.
Required-wins dedup concerns column presence, not nonnull measurement quality.
Temperatures are Celsius, differences K, pressure Pa, valve/damper commands
percent, and fan start/stop/status/resolved proof numeric fractions. Commands
are not feedback. Operating status here is explicitly resolved model-qualified
run proof, not a G36 state, occupancy schedule or served-zone group mode.
No weather, feeder, physical coil pairing or missing point is inferred.

The existing binary-on/off ontology roles retain their semantic metadata.
The source numeric wire transport still uses numeric 0/1 or fractions: typed
Boolean cells are not silently coerced into numeric observations. This profile
does not change any existing role object or invent a whole-role ontology mapping.

## Literal comparison and source controls

`damperPercent <= 5 AND abs(MAT - OAT) < leakDelta`.

The closed-command threshold is inclusively 5 percent, while the temperature closeness comparison is strict. A NULL command is SQL false. Pandas fills it as closed and its conditional gate combines fan OR damper command above 1 percent, followed by row startup. Those differences are disclosed rather than normalized away.

| Canonical control | Default | Bounds | Original wire key |
| --- | --- | --- | --- |
| confirmationSeconds | 900.0 s | 0.0–3600.0 | confirm_min (MIN) |
| leakDelta | 1.111111 K | 0.277778–3.333333 | leak_delta (K) |
| requireRunProof | 1.0 (dimensionless) | 0.0–1.0 | require_run_proof (boolean) |

Confirmation uses canonical seconds through an explicit one-way adapter to the
original `confirm_min` tuner. Preserve the effective wire number and original
rendered literal text/type, including explicit override keys. The defaults and
bounds above are attributed Open-FDD controls, not universal commissioning limits.
Retired and unknown source tuner keys are rejected, rather than becoming hidden
extra gates. No mode suppression, test mode or held-temperature mean is added.

## Timing and missing observations

Every positive interval to the next original row counts only if at most 3600 s.
A longer gap contributes no duration and clears the next confirmation streak;
exactly 3600 s remains eligible. The last row adds no synthetic tail. The current
row's forward duration can reach confirmation and label that entire interval.
These are retrospective batch labels, not an online alarm deadline.

SQL explicitly maps missing predicate observations to raw false. This remains
source screening behavior, not a claim of complete measurement evidence or a
healthy component. Required column omissions are separate shape refusals.
For the four proof-gated rules, whole-history missing resolved proof (when
required), or no own-fan value anywhere, suppresses fault hours/percent to NULL
and covered/active to 0. There is no 5 percent running-sample floor in any of
these six SQL templates. DUCTHI and CMD-1 are explicitly exempt from that proof
aggregate; their source summaries contain no active-hours field.

## Worked hand example

At 0, 300 and 600 s choose damper command = 0 percent, MAT = 10 °C, OAT = 10 °C, and own fan and proof values of 1. Set confirmation explicitly to 0 s for
this worked case; the source default above remains separately tested.
Then 0<=5 and abs(10-10)=0<1.111111. Raw and confirmed are `true/true/true`. Forward holds
are 300, 300 and 0 s, giving 600 s covered and 600 s confirmed fault time.
SATDEV alone starts with its two-row startup bank incomplete at nominal poll 300 s.
The source common-active projection is 600 s in this example. It describes the
approved screening denominator, not valid sensor coverage or physical health.

Exact source-summary decimal strings are separately attributed to the pinned
original PostgreSQL replay after input/manual-contract freeze; common counters
are authored directly from held totals, never reconstructed from rounded hours.
The modern-microsecond case retains exact 1 µs, 1 µs and 0 µs holds without epoch-f64
subtraction. Ordinary values and all adversarial machine-boundary examples remain
clearly separated from commissioned field validation.

## Variant and review boundary

The SQL is primary. Its actual pandas twin and operational runner have documented
startup, role-admission, NULL fallback, quality and display-status differences.
See the frozen six-contract pandas comparison, not just the bare equation or a
null registry function locator. In particular, source coverage can include
missing-data false rows and can exceed proof-active time.

### Historical pre-native checkpoint

The original notes, three diagrams and literal cases are pre-native candidates.
All six language capabilities remain unavailable. There is no live interactive
fault calculator, runtime implementation, public page admission or numerical
AST execution in this checkpoint. Source replay is independent oracle evidence,
not a new OBA kernel or proof of field diagnostic accuracy.

### Current native admission

Python, Rust (including the compiled browser worker) and native PostgreSQL SQL
implement this fixed screening profile with an explicit qualified binding. DuckDB
is unsupported. R, Axon and CDL remain unavailable for this profile. The historical
paragraph above records the earlier checkpoint; current per-target availability
appears in the implementation table.
The authored examples use native evaluation. They do not infer proof, optional
point bindings or equipment identity, and do not establish field diagnostic accuracy.
