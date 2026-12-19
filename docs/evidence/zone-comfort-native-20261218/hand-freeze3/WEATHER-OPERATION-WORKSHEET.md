# Direct-ratio weather/auxiliary operation worksheet

Source owner: zone_shared/weather.py and its immutable Source16b witness; no module imported. Canonical weather temperature is Celsius, RH dimensionless ratio, output dewpoint/wetbulb Celsius. This is a separately versioned canonical stage; Source percent formulas remain unchanged. No comparison predicate is evaluated by converting its ratio observations to Source units.

Dewpoint direct-ratio ordered graph (RN64 after each listed ordinary operation):
1. r=clip(inputRH,0.001,1.0), dimensionless; this is the mathematically corresponding declared formula clip, not a whole-input-domain rejection.
2. a=log(r); b=RN64(17.625*T); c=RN64(243.04+T); d=RN64(b/c); gamma=RN64(a+d).
3. e=RN64(243.04*gamma); f=RN64(17.625-gamma); output=RN64(e/f).
For W1/W2 r=1,T=+0: a=+0,b=+0,c=243.04,d=+0,gamma=+0,e=+0,f=17.625,output=+0. Every nonzero literal denominator is finite/positive; there is no zero division. The hand claim uses log(1)=0, not a guessed log approximation. Existing provided wetbulb+0 is not recomputed; branch ownership is explicit. Full19 and intermediate/units sidecars appear in WEATHER-AUX-QUALITY-HAND6.json.

General empirical wetbulb needs its original percent-valued numeric arguments made explicit in canonical ratio coordinates. Proposed graph: r=clip(inputRH,0.05,0.99); p=RN64(100*r) is the dimensionless empirical formula argument (not a hidden frame-unit conversion or a rule comparison); preserve the original separately rounded operation tree:
- u1=RN64(p+8.313659);u2=sqrt(u1);u3=RN64(0.151977*u2);u4=atan(u3);term1=RN64(T*u4).
- term2=atan(RN64(T+p));term3=atan(RN64(p-1.676331)).
- u5=pow(p,1.5);u6=RN64(0.00391838*u5);u7=RN64(0.023101*p);term4=RN64(u6*atan(u7)).
- out=RN64(RN64(RN64(RN64(term1+term2)-term3)+term4)-4.686035).
This records exact coefficients/order/units before code. Because canonical clipping/scaling can round differently from an already-quantized Source percent observation, no universal bit parity is claimed. General sqrt/atan/pow values are **not numerically frozen goldens in this packet**. Their independent certified numeric expectations remain a blocker before implementing/qualifying that reachable branch; do not synthesize them from a candidate or omit weather derivation. No blanket provider guard or input cap resolves it.

Auxiliary full-body W2 uses ownBAS0/web0: each subtraction/abs is exact0, mean/max0 and three-decimal result0. Canonical diagnostic metric names explicitly use _K, never Source _f labels. Quality includes the fractional fan signal as four valid numeric values (16total valid cells), and its plot carries float64 values0.5/unit1. CO2 W1 has no original BAS; weather source/has_bas metadata is stamped before injection, so sourceweb/has_basfalse/injectedweb are intentionally distinct. W3 separately covers return humidity and status>0.05. No original weather or Source observation is rerun.

Static complete reachable inventory from freeze1 remains unchanged, including dynamic all-column weather alignment/name fallback. Proposed canonical explicit binding must make units known before any weather alias dispatch; the compatibility entry keeps original arbitrary names and natural malformed-carrier errors. New context coverage does not imply the whole dynamic Source domain is closed by these six hands.
