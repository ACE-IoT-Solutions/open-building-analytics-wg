# Literal hand worksheet — unexecuted science projections

All 28 cases use one AHU-1 / OAT-1 series, role
outdoor_air_intake_temperature, degC, UTC origin 2026-01-01T00:00:00Z.
The explicit role-limit control is lo=0, hi=64 and spike_delta=20; these are
hand fixture overrides, not claims about the shipped OAT defaults.
Flatline window=900 seconds, tolerance=1/16 degC; value hold cap and stale
threshold=1800 seconds. Proof=1 except the OFF cases, where it is 0.
RANGE/SPIKE confirmation is explicitly zero; FLATLINE retains its fixed/default
300 seconds. Every true normal hold in these flatline cases exceeds 300 seconds.
STALE has no confirmation or run-proof gate. Its window is the first-to-last
frame time in these controls, not an invented extra final hold.

For each case below, T/F are the published raw AND confirmed row labels.
The final zero-hold sample has F even if a point predicate itself is true.
Fault/covered are SQL per-series seconds; pandas sweep fault seconds equal
fault on this single-series common domain. Divide the two integer durations
by 3600 for the rational hours stored in the JSON. Status is FAULT exactly
when a published T exists; sample count is the number of T labels.

| Rule/kind | Seconds | Values | Labels | Fault | Covered | Generic pandas % |
|---|---|---|---|---:|---:|---:|
| RANGE healthy | 0,900,1800 | 20,21,22 | FFF | 0 | 1800 | 0 |
| RANGE fault | 0,900,1800 | 80,80,80 | TTF | 1800 | 1800 | 100 |
| RANGE boundary | 0,900,1800 | 64,64,64 | FFF | 0 | 1800 | 0 |
| RANGE missing | 0,900,1800 | 80,null,20 | TFF | 1800 | 1800 | 50 |
| RANGE gap | 0,3601,4501 | 80,80,20 | TTF | 2700 | 2700 | 100 |
| RANGE OFF | 0,900,1800 | 80,80,80 | FFF | 0 | 1800 | 0 |
| RANGE irregular | 0,300,1200 | 80,80,20 | TTF | 1200 | 1200 | 100 |
| FLATLINE healthy | 0,900,1800 | 20,21,22 | FFF | 0 | 1800 | 0 |
| FLATLINE fault | 0,900,1800 | 20,20,20 | FTF | 900 | 1800 | 50 |
| FLATLINE boundary | 0,900,1800 | 20,20.0625,20.0625 | FTF | 900 | 1800 | 50 |
| FLATLINE missing | 0,900,1800 | 20,null,20 | FFF | 0 | 1800 | 0 |
| FLATLINE gap | 0,3601,4501,5401 | 20,20,20,20 | FFTF | 900 | 3600 | 50 |
| FLATLINE OFF | 0,900,1800 | 20,20,20 | FFF | 0 | 1800 | 0 |
| FLATLINE irregular | 0,600,1500,2100 | 20,20,20,20 | FFTF | 600 | 2100 | 28.57 |
| SPIKE healthy | 0,900,1800 | 20,21,22 | FFF | 0 | 1800 | 0 |
| SPIKE fault | 0,900,1800 | 20,50,50 | FTF | 900 | 1800 | 50 |
| SPIKE boundary | 0,900,1800 | 20,40,40 | FFF | 0 | 1800 | 0 |
| SPIKE missing | 0,900,1800 | 20,null,50 | FFF | 0 | 1800 | 0 |
| SPIKE gap | 0,3601,4501,5401 | 20,50,80,80 | FFTF | 900 | 3600 | 50 |
| SPIKE OFF | 0,900,1800 | 20,50,50 | FFF | 0 | 1800 | 0 |
| SPIKE irregular | 0,300,1200 | 20,50,50 | FTF | 900 | 1200 | 75 |
| STALE healthy | 0,900,1800,2700,3600 | 20,20,20,20,20 | FFFFF | 0 | 3600 | 0 |
| STALE fault | 0,3600 | 20,20 | TF | 1800 | 3600 | 100 |
| STALE boundary | 0,1800,3600 | 20,20,20 | FFF | 0 | 3600 | 0 |
| STALE missing | 0,900,1800,2700,3600 | 20,null,null,null,20 | TFFFF | 1800 | 3600 | 25 |
| STALE gap | 0,7200 | 20,20 | TF | 5400 | 7200 | 0 |
| STALE OFF | 0,3600 | 20,20 | TF | 1800 | 3600 | 100 |
| STALE irregular | 0,600,3000,3600 | 20,20,20,20 | FTFF | 600 | 3600 | 66.67 |

RANGE missing holds 80 from 0 to 1800 after removing the null sensor sample;
its generic row-mask percentage still counts only the 900-second first row.
The 3601-second value gap contributes 1800 covered seconds before the gap,
plus subsequent holds; it does not contribute its 1801-second silent tail.
Flatline cannot reach its 900-second window after a restarted gap until 4501;
its final sample has no hold. SPIKE requires strict >20, so exactly 20 is not
a fault; the post-gap first point has no eligible predecessor.
STALE subtracts 1800 from each interval longer than 1800: 3600 gives 1800,
7200 gives 5400, and the irregular 600-to-3000 interval gives 600.

Generic pandas percentage is a separate original runner field: it uses the
published row mask and forward frame holds with gaps >3600 omitted, before
the sweep hours/count override. Thus STALE's 7200-second gap has sweep fault
5400 but generic percentage zero. Its missing case has a 900-second true row
in a 3600-second frame (25%), and irregular has a 2400-second true row in
3600 (66.67%). The sweep percentage is not silently substituted.

No full RuleResult metrics, quality, notes, provenance or public error envelope
is asserted by these projections. No source oracle or native evaluator has
validated them. Future hand-hour comparison policy is predeclared at 1e-12 h
for these at-most-four nonnegative intervals; exact arrays/counts/status remain
exact. This does not alter any existing expected corpus or tolerance.
