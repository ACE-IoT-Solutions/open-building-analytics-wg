# Predeclared primary seven-kind arithmetic

Independent source arithmetic only; no new detector/oracle calls at this freeze.
These21 proposed cases become public-vector inputs only after contract review and
explicit unit/binding projection. Existing source73/74/110 data are unchanged.
Use source-valued temperatures here so no K conversion is silently assumed exact.

Every case has six observations and physical pump_operating_status=1 plus
resolved operating_status=1, explicit resolved binding, fan command1, poll900s,
startup600s. Source ceil(600/900)=1 means every physical row is active even in the
irregular case; elapsed-time startup must not be substituted. Weather WB20°C,
water30°C for APR/FAN fault or water20°C for OPT fault. Thus APR10>4.444444,
FAN10>(3.888889+2.777778), OPT20<((20+3.888889)−1.111111).
All are strict, clearly separated binary64 comparisons with finite inputs.

Repeat the following seven kinds for EACH original identity:

| Kind | Clock offsets seconds / change | Independent expected science |
|---|---|---|
| fault | [0,900,1800,2700,3600,4500] | raw111111; confirmed111111; six fault samples; five900s holds=4500s=1.25h; tuple/display1.25h,100%; FAULT |
| healthy | same clock; APR/FAN water20, OPT water30 | raw/confirmed000000; tuple/display0h,0%; PASS |
| boundary | same clock; water=WB20; approach/excess/slack differences ALL0 | strict equality false for each ordered equation; raw/confirmed000000;0h/0%; PASS |
| missing | same clock; water allNULL, explicitly bound | SKIPPED_MISSING_ROLES, missing supply_condenser_water_temperature, no summary/masks; not a healthy observation |
| gate_off | same clock; physical pump all0 while resolved operating_status remains1 | physical whole-column known off wins; active count0,coverage0<5%; SKIPPED_EQUIPMENT_OFF; resolved proof cannot bypass the physical gate |
| gap | [0,900,1800,6300,7200,8100], confirm1800s | positive eligible holds [900,900,0,900,900,0]; raw111111; confirmed011011 (gap reset occurs AFTER the preceding gap row); four confirmed samples, eligible fault holds1800s=.5h of3600s=1h;50%; FAULT |
| irregular | [0,450,900,2700,3600,4500], confirm900s | holds [450,450,1800,900,900,0]; raw111111; confirmed011111; five confirmed samples;4050/3600=1.125h of1.25h;90%; FAULT; display round(1.125,2)=1.12 |

All non-skipped cases have six active samples/100% physical coverage and six
assessed resolved-proof samples. Last hold0 remains a sample and can remain
confirmed. The gap example deliberately separates sample count from fault hours.
None of these hour calculations require a fitted tolerance: each held-hours term
is dyadic (.125/.25/.5 or0), all sums are exactly representable and positive. The
irregular decimal halfway1.125 rounds ties-to-even to1.12, independently of any
candidate rounding helper. Other quality/output metadata must be projected from
its independently cited rules before complete public expected envelopes are frozen;
this table is not a claim of21 complete conformance vectors today.
