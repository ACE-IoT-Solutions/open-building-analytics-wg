# Coverage closure of the planned source-only expansion

525 complete literal controls are frozen: 395 success projections and130 proposed adapter
refusals. Counts by inventory ID: SCHED-1 109; SCHED-MOTOR-OFFHRS147; SCHED-247118;
SHORT-CYCLE151. These include exact closed-request materializations of the first28 reviewed
hand cases; the original four case files, source pins and original packet manifest remain
byte-identical. Expansion answers require independent review; no source execution occurred.

| Planned group | Literal control IDs / evidence |
|---|---|
| SCHED-1 temperature endpoints and default digits | temperature-low/high-below/equal/above; low-default-digits-20p5555556/20p5555558/20p555556. Inclusive default20.5555556 is preserved independently of pandas fallback20.555556. |
| SCHED-1 proof/occupancy meanings | fan-*; occupancy-* triplets, all eight labels with uppercase/space, numeric/negative strings, unknown label, NULL, invalid/out-of-range text, NaN and signed Infinity with pinned PG source authority. |
| SCHED-1 missingness and tuner branches | Each of occupancy_status/supply_fan_operating_status/zone_air_temperature absent/all-null/one-null. confirm-* includes0/600/1800/3600 and1us side controls. comfort_low/high endpoint overrides, inverted-band and inverted-band-null-fallback. |
| MOTOR priority and masking | proof-* for all nine own roles; priority-off/null-* for each adjacent ranked pair; unused-lower-proof-* for every lower role under own fanON; each occupancy/satisfaction/proof absent/all-null/one-null; all-missing. |
| MOTOR source units and thresholds | threshold-<role>-below/equal/above for all nine roles; satisfied-* includes percent.5 and exact49.999999999 guard representation; fraction-.1/.3/1 triplets; unknown-occupancy; confirm-0/600/1800/3600 and confirm-triplet-* with1us edges. |
| SCHED-247 proof and commands | proof-* for all nine roles, priority-off/null-* for every adjacent pair, unused-lower-proof-*; current.05A, tower/CHW.5 and fan.05 threshold triplets. proof-absent/all-null/one-null distinguishes unknown from OFF. |
| SCHED-247 completeness and qualifier | min-proof-below/equal/above around77760s in a21.6h observed window; completeness-86400/108000 triplets around90% known time with unknown tails; share-80/95/100 below/equal/above where physically possible; confirm-0/3600 and confirm-first-interval triplet. |
| SHORT-CYCLE proof choice | proof-* for all five candidates, window-priority-off-* skips higher allOFF for lower everON, window-first-bound-all-off, window-later-higher-on; unused-lower-proof-*; exact current5A/power1kW threshold triplets with W adapter explanation. |
| SHORT-CYCLE duty and observed endpoints | duty-* covers-.1 through1.1, exact.05/.95, weighted-on-time-below/equal/above; partial-chain-run-start/after-full-1/2/3/4; truncated-initial/final-cycle; last-nonoff-stop-timestamp; null-proof-neighbor-bridge and chosen-proof-absent/all-null. |
| SHORT-CYCLE counts and tuners | default-count-2..7, isolated-start-count-5/6/7 with explicit secondary threshold10; parameter-* endpoint/fractional overrides; min-on-override-60/1800/100.5 triplets; short-count-override-1/10 at adjacent counts; start-count-override-2/20 at adjacent counts. Both branch counts are retained even when one masks the other. |
| SHORT-CYCLE windows/coarse/gaps | sql-range-age-3599p998999/3599p999/3599p999001/3599p999999/3600; interval-899p999999/900/900p000001/3600/3600p000001; coarse-floor-fault; no-proof; insufficient-proof-single-row; gap-exact/above. |
| All four procedures | original28-* retains all seven required kinds; single-row, all-missing, final-only-raw (SCHED-247 final-only-on), gap-exact/above; original28-irregular preserves uneven timing. All histories are literal UTC instants, no nominal-row approximation. |
| Identity and clock domain | clock-extra-zero-tail/extra-many-zero-tails accept exact zero tails. Three isolation-* requests per rule keep the same clock/values across distinct equipment/site identities. refusal-within-equipment-duplicate and refusal-reversed-times demonstrate only within-equipment restriction. |
| Typed refusals | Unknown top key/profile/rule; wrong equipment kind, missing binding witness; empty history; wrong column length/unknown column/current-as-MOTOR/feeder proof; bool/numeric string/out-of-float8 cells and bare-NaN JSON; malformed/offset/leap-second/nonzero-submicrosecond/impossible-date clocks; unknown tuner and below/above/bool for every actual tuner; invalid/bool pollSeconds. Phase-order fixtures freeze timestamp-before-column and length-before-cell/parameter error paths. |

Impossible-domain controls are explicit rather than fabricated. A runtime share above100%
is impossible because proven ON is a subset of proven known nonnegative held time; the
100% above-parameter case is therefore an adapter range refusal, and exact100/below100
are positive-domain cases. A negative confirmation threshold lies below the admitted zero
minimum, so its below-zero case is a parameter refusal. Source counts are integers: equality
to a fractional count tuner cannot occur; adjacent integer counts demonstrate its strict or
inclusive comparison. A SCHED-247 final-only ON sample holds0s, so no earlier ON means
share0 and a nonqualifying window; final-only-on freezes that scientific limitation.

`pending-source-probes.json` freezes source transport/missing-column probes with pending
exception identities. Finite accepted fixtures are not relabeled hypothetical overflow
cases. The static authoring snapshot `arithmetic-authoring.py.txt` records every declared
role/raw/event judgment and Fraction calculation for independent peer inspection. It is
excluded from the blind author archive with all hand answers and their hashes.
