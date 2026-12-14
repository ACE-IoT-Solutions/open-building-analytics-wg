# Pre-native source-stage arithmetic

These calculations were written by hand from the pinned SQL. They are proposal witnesses, not generated expected files or completed rule vectors. No upstream or OBA numerical implementation was executed. The actual full rule input/expected corpus will follow root/peer profile approval.

## Forward confirmation labels the current interval

Take raw=[true,true,true], UTC offsets [0,300,600], canonical confirmationSeconds=300 (wire confirm_min=5), no gaps and all other guards already true. Held seconds=[300,300,0]. The source true-streak totals are [300,600,600], so confirmed=[true,true,true] and fault/covered/active each 600s when proof is on. At the first observation, the canonical elapsed-at-observation timer would still be false. Do not copy that canonical result into this family.

At canonical confirmationSeconds=600 (wire confirm_min=10) with the same rows, confirmed=[false,true,true] and faultSeconds=300. The first row contributes to the timer even though it is not itself confirmed. The last true row holds zero time.

## Oversized gaps reset confirmation at the next row

Raw all true, offsets [0,300,4200,4500,4800], canonical confirmationSeconds=600. Held=[300,0,300,300,0]; gap_after at 300 is true because3900>3600. Streak totals=[300,300,300,600,600], confirmed=[false,false,false,true,true], fault 300s,covered=active=900s for all-on proof. The oversized interval contributes nothing and does not add a synthetic event or an assumed fan-off sample to row windows.

## Partial row restart window versus complete startup

Poll300s and fixed mode delay10min give2 rows. With all fan-on rows at offsets [0,300,600], a partial mode-stable window already passes at 0. A full2-row startup window fails at 0 and passes at 300. Thus FC2 can evaluate its current mixing predicate at the first row, while FC3/5/8/9 and FC6's complete mode window cannot. FC7's full startup likewise waits for its second row.

If fan=[off,on,on] at [0,300,600], both mode and full startup pass first at 600; the last off observation has left the two-row window. This is a row-count rule, not an injected deadline600s after the on transition at 300.

## Retrospective FC4 counts, without borrowing canonical state labels

Choose canonical maxEntriesPerState=1 and confirmationSeconds=600, admitted wire delta_os_max=1 and confirm_min=10, within source tuner bounds. Use source SQL states [1,2,1,2,1] at UTC offsets [0,300,600,900,1200], all resolved proof and own fan on, mode entirely unbound. Source commands can be C=H=0,D=[0,100,0,100,0]. First row is no entry; entries into state 2 occur at 300/900 and into state 1 at 600/1200. Both destination counts are 2>1 in hour 0, so every row of that hour has raw=true, including0 before the later entries exist.

Held=[300,300,300,300,0]. Confirmation totals=[300,600,900,1200,1200], confirmed=[false,true,true,true,true]. Source faultSeconds=900,covered=active=1200, faultPercent=75. This is a retrospective batch result, not an online alarm at 0.

For a boundary variant, put those states at [3300,3600,3900,4200,4500]. Hour 0 has no entries and raw=false at 3300. In hour 1, entries into state 2 at 3600/4200 and state 1 at 3900/4500 both count2. The transition at 3600 counts because LAG spans hours. Raw=[false,true,true,true,true], confirmed=[false,false,true,true,true], fault 600s,covered=active=1200s, faultPercent50.

## Mode-asof boundary has no synthetic expiry

FC4 mode is observed on at 0; subsequent mode cells are NULL. Physical rows [0,3600,3660,3720] see mode_known=[1,1,0,0], because the age test is inclusive<=3600 at the3600 row. Its next 60s hold remains covered; source mode-known is not reevaluated inside that interval. Held after the mode mask=[3600,60,0,0]. With proof on, covered=active=3660s. No row is inserted at 3600+epsilon. If every mode value were NULL in the entire window, source fallback instead makes every row known/on.

## Sample floor is not a duration fraction

Use21 rows: first row at 0 has own fan on; rows at 3600,3601,...,3619 have own fan off, while resolved operating_status remains1. First hold3600s is within the inclusive max gap. Only 1/21 samples is fan-on, so coverage sample percentage=100/21≈4.7619<5. Source fault_hours and fault_pct are forced0, even if the first long interval was internally confirmed. Covered and active are 3619s under the source mask (known fan state plus resolved proof), not0. Preserve the floor as a distinct source diagnostic; do not describe this as canonical elapsed coverage.

## SQL/Pandas FC6 clipping counterexample

Choose R=20°C,O=10°C,M=25°C, canonical design 0.2m³/s,total 1m³/s (admitted wire 200L/s,1000L/s), error 15pp, guard2K; all required source guards are ready. Separation10>=2. SQL ratio=(25−20)/(10−20)=−0.5; design/total=.2; mismatch=abs(−.5−.2)*100=70pp, so SQL raw=true. The cookbook's lower clipping changes the thermal fraction to0, mismatch20pp, still true at 15pp. To discriminate, set error 30pp: SQL remains true70>30; pandas becomes false20>30. These source tuners permit30pp. Do not copy a clipped pandas result into the SQL-primary card.

## Missing and off proof are distinct public source outputs

If the resolved gate is enabled and every operating_status cell is NULL, the source no_run_proof flag is 1 regardless of a known own fan. Its public faultHours/faultPercent are NULL and covered/active are 0. If a known operating_status cell is 0 instead, COUNT is nonzero: the source is not globally skipped, raw is 0 while that proof is off, and ordinary held time remains covered. A separate OBA assessment projection must not erase this source distinction.

## Empty history is an absent SQL result row

With zero history rows, the equipment GROUP BY creates no final row. Preserve sourceSummary=null, empty raw/confirmed arrays and a separately identified no_data assessment projection. Do not fabricate four source summary zeros, and do not confuse this with the nonempty no_run_proof row described above.

## Per-predicate exact numerical witnesses

These isolate each stateless source predicate with other source guards already ready. Integer allowances/fan rise are explicit tuner overrides within the source bounds, not claims about shipped defaults. Confirmation and raw CASE masks are separate calculations above.

| Variant | Hand calculation and discriminator |
|---|---|
| FC1 | PSP=250Pa,P=200Pa,eP=25Pa,V=87%,eV=13pp:200<225 and 87>=87, so true. P=225 gives strict equality false. |
| FC2 | R=20,O=10,M=7,all three errors 1:8<min(19,9)=9, true. M=8 gives 9<9 false. Unequal-error notebook discriminator: R=20/eR=3,O=19/eO=1,M=17.5/eM=0 gives 17.5<min(17,18), false; choosing the raw-lower O branch would incorrectly give true. |
| FC3 | R=20,O=10,M=23,errors 1:22>max(21,11)=21, true. M=22 is equality false. Unequal-error discriminator: R=20/eR=1,O=19/eO=3,M=21.5/eM=0 gives 21.5>max(21,22), false; raw-higher R branch would give true. |
| FC4 | The preceding five-row hour example gives destination counts2/2, so max2>delta1 is true. At delta2 equality is false; this is not a count of all transitions against2. |
| FC5 | S=19,M=20,eS=eM=1,f1,H=2%,H_on1% gives 20<=20, true. H exactly1 fails the strict command-on predicate even at thermal equality. |
| FC6 | R=20,O=10,M=14,canonical design 0.2m³/s,total 1m³/s (wire 200/1000L/s) gives fraction.6,target.2,mismatch40pp. Guard2 is met by separation10;40>15 is true. At error 40 equality is false. |
| FC7 | S=17,SP=20,eS=1,H=90%,full90% gives 17<19 and 90>=90, true. S=19 is thermal equality false; H=89 fails full-command gate. |
| FC8 | S=20,M=14,f1,eS=3,eM=4 givesabs(20−1−14)=5 and RSS5, strict equality false. S=20.5 gives 5.5>5 true, with D10%>5%,C=0%<10%. |
| FC9 | O=25,eO=1,SP=20,f1,eS=1 gives 24>20 true; O=21 gives 20>20 false. D10%,C=0% satisfy source actuator proxies. |
| FC10 | M=20,O=14,eM=3,eO=4 gives 6>5 true, with C=2%>1%,D91%>90%. D90% fails the source strict full-open proxy. |
| FC11 | O=15,eO=1,SP=20,f1,eS=1 gives 16<18 true; O=17 gives 18<18 false. Use C=2%,D91%. |
| FC12 | S=23,eS=1,f1,M=19,eM=1 gives 21>20 true, with C=2%,D0%. S=22 gives 20>20 false, unlike canonical G36 inclusive equality. |
| FC13 | S=22,SP=20,eS=1,C=90%,full90%,D0% gives 22>21 and 90>=90, true. C=89 fails full cooling; S=21 is thermal equality false. |
| FC14 | EC=20,LC=13,eEC=3,eLC=4,f1 gives 7>=5+1=6 true; LC=14 gives inclusive6>=6 true. C=0%,D10%,H=0 satisfy the source inactive/economizer expression. This uses the upstream PLUS term, not the later-p canonical MINUS variant. |
| FC15 | EH=20,LH=27,eEH=3,eLH=4,f1 gives 7>=6 true; LH=26 gives inclusive equality true. H=0%,D10%,C=0% satisfy the inactive/economizer branch. H=2% fails inactive heating; missing H makes SQL CASE raw0 rather than a closed-coil assumption. |

## Canonical SI is the starting point

All temperature, pressure and command values in the preceding witnesses are canonical°C/Pa/percent, identical in source wire units. Confirmation starts in seconds; minutes shown above are the admitted wire conversion. FC6 starts with canonical aggregate flow1m³/s and design 0.2m³/s, whose one-way wire values are exactly1000 and 200L/s as binary64, so the target fraction is.2. No input is silently treated as canonical L/s.

For an explicit nonexact unit witness, canonical flow1e−7m³/s is first rounded to its admitted binary64, then multiplied by1000.0. The wire result is 9.999999999999999e−5L/s, not the distinct binary64 produced by directly parsing source decimal0.0001. `wire-conversion-witnesses.json` records these conversion coordinates independently of any FDD code; no raw or confirmation labels are generated there. Strict-boundary hand fixtures must use the admitted wire value on both native and oracle paths.
