from pathlib import Path
from html import escape
import hashlib,json,stat
out=Path('/tmp/oba-zone3-original-teaching-source-20261218')
base=Path('/tmp/oba-zone-three-canonical-native-source-20261218/source-successor3')
hand=Path('/tmp/oba-zone-three-canonical-contract-hand-20261218/freeze3')
url='https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/open_fdd/rules/cookbook_catalog.py'
items=[dict(id='zone-co2-hi',title='Zone CO₂ indicator high',line='1493-L1497',catalog='2712-L2720',desc='Screens an occupied zone for a carbon-dioxide concentration ratio above a chosen indicator. A sustained result asks for investigation of the measurement, occupancy and ventilation context; it does not establish a ventilation-code or health violation.',why='A rising occupied-zone signal can help prioritize a ventilation or occupancy investigation. This page assigns no health-risk level, outdoor-air rate or energy saving from the signal alone.',inputs='| zone_air_co2 | concentration ratio, unit1 | Required observation. Missing or all-unknown observations skip. |\n| occupancy_status / commissioned calendar | opaque context, unit1 | Needed for default occupied assessment; preserves numbers, Booleans and labels. |',expr=r'R_i=\operatorname{present}(x_i)\land(x_i>c)\land O_i',symbols='| x | admitted CO₂ concentration ratio |\n| c | co2_high_ratio; default0.001 |\n| O | occupied mask |',param='| co2_high_ratio | ratio, unit1 | 0.001 | Finite binary64 configuration; no new range cap. |',example='The frozen fault hand uses x=0.002 at all four rows and the default c=0.001. Each strict comparison is true. Equality at x=0.001 is false; 0.0005 is below the indicator. These are literal ratio comparisons; no ppm scaling occurs inside the predicate.',causes='Check sensor zero/span and placement, actual occupancy, outside-air delivery, schedules and recent overrides. Compare trends with operating records before changing outdoor-air settings.',limits='An indicator is affected by occupancy pattern, mixing, sensor placement and calibration. A false or missing occupancy context can suppress or mis-time the assessment. A PASS is not a ventilation adequacy certificate.',logic=['Finite known CO₂ ratio?','ratio > 0.001 AND occupied','forward holds → confirmation'],sensor='CO₂ ratio x',threshold='x > 0.001',mathside='default c=0.001',variants='The pinned OpenFDD Source profile compares ppm and has a separate original parameter/confirmation convention. This canonical proposal compares ratio directly and defaults to300s; it is not bitwise unit-roundtrip equivalence.'),
dict(id='zone-rh',title='Zone humidity band',line='1500-L1511',catalog='2721-L2731',desc='Screens occupied observations for relative humidity outside a selected band. A zone sensor supplies the first choice; return-air humidity is used only under the declared fan eligibility rule.',why='Repeated out-of-band observations help organize a comfort, moisture or sensor investigation. The chosen educational band is not a universal acceptance criterion for every occupancy or specialist space.',inputs='| zone_air_relative_humidity | RH ratio, unit1 | Preferred per-cell observation; optional. |\n| return_air_relative_humidity | RH ratio, unit1 | Fallback only where zone RH is missing and fan eligibility is true. |\n| supply_fan_operating_status / supply_fan_command | dimensionless signal, unit1 | Status first; command is consulted only where status is missing. |\n| occupancy_status / commissioned calendar | opaque context, unit1 | Default occupied assessment context. |',expr=r'h_i=\begin{cases}z_i&\operatorname{present}(z_i)\\r_i&\text{otherwise}\end{cases},\quad F_i=(s_i>0.05)\text{, else }(u_i>0.05)\text{ only if }s_i\text{ missing},\quad R_i=\operatorname{present}(h_i)\land(\operatorname{present}(z_i)\lor F_i)\land(h_i<a\lor h_i>b)\land O_i',symbols='| z,r,h | zone, return and selected RH ratios |\n| s,u,F | status, command and fan eligibility |\n| a,b | rh_low_ratio0.3, rh_high_ratio0.6 |\n| O | occupied mask |',param='| rh_low_ratio | RH ratio, unit1 | 0.3 | Finite binary64 configuration. |\n| rh_high_ratio | RH ratio, unit1 | 0.6 | Finite binary64 configuration; no invented0..1 observation clamp. |',example='The frozen fault hand has zone RH0.25 at every row, occupied context and no fan dependency because zone RH is present. Since0.25<0.3, all raw flags are true. At exactly0.3 or0.6 both strict out-of-band comparisons are false. A0.5 signal is retained as0.5; it is not guessed to mean50% or coerced to a Boolean at ingress.',causes='Check RH calibration, location and wetting; compare zone and return trends; inspect fan status/command quality, outdoor moisture, humidification/dehumidification and relevant schedules.',limits='No role is universally required because zone and return paths are alternatives. Missing RH can produce rawfalse and even PASS in an assessed branch: that is not proof of acceptable comfort. Return RH without either usable fan point has a separate missing-fan skip; an existing all-off fan can instead suppress judgment. Missing-data outcomes must be read with quality and gate evidence.',logic=['zone RH else return RH','zone present OR status-first fan >0.05','strict outside[0.3,0.6] AND occupied'],sensor='Zone RH z / return RH r',threshold='h < 0.3 OR h > 0.6',mathside='endpoints remain inside',variants='The Source profile uses percent RH and its own command-normalization behavior. The canonical profile uses explicit ratio and numeric/Boolean signal bindings; percent conversion, if commissioned, occurs once at the boundary with a witness. No generic numeric replacement of the Boolean ontology roles is implied.'),
dict(id='zone-temp-sp',title='Zone temperature versus setpoints',line='1514-L1528',catalog='2732-L2741',desc='Screens an occupied zone whose temperature is above its cooling target plus a tolerance, or below its heating target minus that tolerance. Each direction falls back independently to a single effective setpoint when its own directional target is missing.',why='Persistent departures can prioritize a comfort or control investigation. The screen does not establish the thermal-comfort conditions of occupants or diagnose which component is responsible.',inputs='| zone_air_temperature | °C | Required observation; missing/all-unknown observations skip. |\n| zone_cooling_air_temperature_setpoint | °C | High-side target; per-cell fallback to effective setpoint. |\n| zone_heating_air_temperature_setpoint | °C | Low-side target; independent per-cell fallback. |\n| zone_air_temperature_setpoint | °C | Optional effective target used only for a missing directional side. |\n| occupancy_status / commissioned calendar | opaque context, unit1 | Default occupied assessment context. |',expr=r'C_i=\operatorname{coalesce}(C_i^{dir},E_i),\quad H_i=\operatorname{coalesce}(H_i^{dir},E_i),\quad R_i=\operatorname{present}(T_i)\land[(T_i>\operatorname{RN64}(C_i+\tau))\lor(T_i<\operatorname{RN64}(H_i-\tau))]\land O_i',symbols='| T | zone temperature, °C |\n| C,H,E | cooling, heating and effective targets, °C |\n| τ | temperature tolerance, K |\n| RN64 | binary64 rounding at the written operation |\n| O | occupied mask |',param='| temp_tol | temperature difference,K | 2.777778 | Finite binary64 configuration;2K is the hand override, not the default. |',example='The frozen fault hand explicitly overrides temp_tol=2.0K. It uses T=25°C and effective target22°C, so the high bound is22+2=24°C and25>24 is true. The low bound is22−2=20°C. With this override, exactly20°C and24°C are healthy strict boundaries. This example must not be captioned as the2.777778K default.',causes='Check zone sensor and target availability, occupied schedule, effective-mode targets, heating/cooling delivery and overrides. Confirm whether a side is using its directional target or the fallback before retuning tolerance.',limits='Missing targets can leave one or both comparisons unknown without making a missing zone-temperature error. No target is inferred from a comfort band. Physical-quality cleanup, sensor bias and operating context can materially change which samples reach the comparison.',logic=['cooling/effective and heating/effective','T > C + τ OR T < H − τ','occupied → forward confirmation'],sensor='Zone temperature T / targets',threshold='directional targets ± τ',mathside='default τ=2.777778K; hand τ=2K',variants='The Source setpoint screen is distinct from a fixed comfort-band rule. The canonical proposal retains directional addition/subtraction order and explicit SI units; it does not rewrite the comparison as a temperature difference or silently substitute a fixed band.')]
common_timing='''For a datetime row i, use its forward interval to the next row. A positive interval at most3600s contributes its duration; a negative, duplicate or over3600s interval contributes zero. The terminal row contributes zero duration. Confirmation default300s accumulates eligible held time in the active raw streak; the current row includes its own forward hold. This retrospective accounting is not an online300s waiting promise. A preceding gap greater than3600s resets the next streak. An irregular grid is not replaced by a nominal sample count. Startup is a separate row-based occupancy gate using ceil(startup_seconds/max(poll_seconds,1)); its default0 adds no holdoff.'''
params='''| Parameter | Unit | Default | Declared domain / basis |
|---|---|---|---|
{special}
| confirm_seconds | s | 300 | Finite binary64 canonical configuration; original Source default is separately recorded. |
| startup_seconds | s | 0 | Finite binary64; no-delay branch at≤0. |
| minimum_active_coverage_pct | % | 5 | Finite binary64; compares occupancy-gate coverage. |
| min_valid_coverage | ratio | 0.5 | Finite binary64; quality metric threshold. |
| require_occupied | Boolean | true | Exact Boolean configuration. |
| require_operational_gates | Boolean | true | Exact Boolean configuration. |

These are draft API domains, not recommended commissioned tuning ranges. No extra min/max cap is proposed here. The maximum eligible hold3600s is a fixed timing policy, not a new adjustable parameter. apply_quality defaults true; skip_weather_merge defaults false. Do not confuse a false configuration flag with an opaque observed occupancy value.'''
for d in items:
 p=out/d['id'];(p/'figures').mkdir(parents=True)
 source=f'[Pinned OpenFDD predicates]({url}#L{d["line"]}) and [catalog definition]({url}#L{d["catalog"]})'
 content=f'''# {d['title']}

Unpublished original teaching draft • CC BY4.0 • canonical profile `oba-zone-comfort-si-pandas-v1` • all implementations NIM. Educational reference screening logic, not commissioned controls.

## 1. Plain description

{d['desc']}

## 2. Why it matters

{d['why']} The thresholds below are implementation choices supported by {source}, not copied standard requirements.

## 3. Applicability

The proposed catalog includes VAV, other zone, heat-pump and baseboard contexts{'; RH additionally includes air handlers' if d['id']=='zone-rh' else ''}. Equipment applicability is explicit and does not infer type from an identifier. These three rules are exempt from a separate equipment run-proof gate; modeled occupancy still controls default assessment. If occupancy is unavailable and require_occupied is true, the result is not assessed. Available unoccupied context suppresses raw faults; disabling the outer operational gate does not silently disable the kernel's require_occupied policy.

## 4. Inputs

| Logical binding | Unit/carrier | Missing behavior |
|---|---|---|
{d['inputs']}

These are internal logical names; proposed dedicated global role bindings remain unapplied. Explicit sourceUnit conversion precedes evaluation and records original/effective carriers. Numeric-looking strings are not canonical numeric observations. Actual finite numbers and Booleans are distinct; Boolean-containing signal channels preserve object identity while homogeneous numeric channels remain float64. On RH fallback, status0.0/False blocks command fallback; only missing status permits command. Fractional signal0.5 exceeds0.05; no0/1 cap or magnitude-based percent guess is made.

## 5. Math

$$
{d['expr']}
$$

| Symbol | Meaning |
|---|---|
{d['symbols']}

Only direct admitted SI values enter these predicates. Strict equality is not an exceedance. Mask truth is later combined with gate and confirmation owners; it is not already fault duration.

## 6. Diagrams

![Equipment and logical observations](figures/equipment.svg)

![Ordered screening logic](figures/logic.svg)

![Retrospective forward holds and confirmation](figures/timing.svg)

The drawings are original explanatory schematics, not commissioned wiring or a live trend. {common_timing}

## 7. Parameters

{params.format(special=d['param'])}

## 8. Worked example

{d['example']}

| Row time,s | Raw | Forward hold,s | Confirmed | Counted fault hold,s |
|---|---|---|---|---|
| 0 | true | 300 | true | 300 |
| 300 | true | 300 | true | 300 |
| 600 | true | 300 | true | 300 |
| 900 | true | 0 | true | 0 |

This is the independently frozen `{('openfdd.'+d['id']+'--fault')}` hand, not a candidate run. Total fault time900/3600=0.25h; four confirmed samples do not mean four300s holds. Active time is also0.25h, so this hand's percentage is100%. The frozen notes string rounds the displayed hours; the typed0.25h value remains authoritative. Full raw/confirmed indices, quality, counts and all19 logical fields remain separate expected evidence.

## 9. False positives and limits

{d['limits']} Canonical wrong-kind/nonfinite numeric observations are semantic unknowns even when apply_quality is false. With cleanup disabled, finite physical-invalid values may reach the predicate while quality reasons remain visible. Commissioned legacy quantity/bound ownership is still under review; the negative-value/no-bound source finding is not resolved by this page. Weather enrichment adds context and derived plots/metrics; it does not establish provider equivalence or full calendar/clock-domain qualification.

## 10. Likely causes and next checks

{d['causes']} Review raw carriers, effective units, occupancy, gaps, quality reasons and target provenance before treating a flag as a physical fault. No automatic control action is prescribed.

## 11. Variants

{d['variants']} Source compatibility's43 files, the separately observed40 weather controls, and27 canonical hand records retain their exact prior identities. No source or field assessment is newly verified by this teaching draft.

## 12. Provenance

Basis: open-source-code for the pinned OpenFDD16b34032 predicate/catalog and original runner/calendar structure; oba-original for direct-SI binding, seconds, fingerprint contract, hand derivations and these words/figures. {source}. Exact local witnesses and hashes are in `../AUTHOR-BASIS.json`; canonical contract freeze3 and source-successor3 are named separately. OpenFDD code is MIT; no code or standard clause/table is reproduced here. Original prose and all three figures: ©2026 Open Building Analytics contributors, licensed CC BY4.0. See [licence terms](https://creativecommons.org/licenses/by/4.0/). Attribution should retain title, author, licence and changes.

## 13. Implementations

| Language | Current canonical status |
|---|---|
| Python | NIM; handwritten source pending private whole qualification and installed admission. |
| Rust / SQL / R / Axon / CDL | NIM for this canonical profile. |

Nothing on this page promotes a card, grants a conformance level, registers a vector, claims whole-rule verification or changes current reports. Named Source-profile qualifications have their own dated scope. Proposed schema, roles, publication and physical artifact gates remain Root-owned prerequisites.

## 14. Vectors

The frozen21 minimum hands cover healthy, fault, boundary, missing, gap, gate_off and irregular for each rule; six additional whole-result weather/quality hands make27. All are unexecuted canonical hand expectations at this source epoch. The39 successor3 supplements address carrier/binding/configuration/plot/quantity details; they are not replacement seven-kind vectors. Downloadable publication/registry wiring is pending; no fabricated CSV or transformed expected values are supplied here. Exact case IDs and original pins are linked in `../AUTHOR-BASIS.json`; no expected bytes are edited by this draft.
'''
 (p/'notes.md').write_text(content)
 def svg(kind,body,desc):
  return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="360" viewBox="0 0 960 360" role="img" aria-labelledby="title desc"><title id="title">{escape(d['title'])}: {kind}</title><desc id="desc">{escape(desc)}</desc><metadata>Original Open Building Analytics contributors,2026. CC BY4.0. Educational unpublished schematic.</metadata><rect width="960" height="360" fill="#fff"/><g font-family="sans-serif" fill="#152535"><text x="32" y="35" font-size="22">{escape(d['title'])}</text>{body}<text x="32" y="335" font-size="13">Original CC BY4.0 • draft / NIM • educational screening, not controls</text></g></svg>'''
 equipment=f'''<rect x="40" y="75" width="490" height="200" rx="12" fill="#eff6fa" stroke="#315f76"/><text x="65" y="108" font-size="18">Occupied zone / explicit equipment context</text><rect x="70" y="137" width="430" height="55" fill="#fff" stroke="#315f76"/><text x="85" y="170" font-size="19">{escape(d['sensor'])}</text><path d="M530 170 H610" stroke="#315f76" stroke-width="3"/><rect x="610" y="135" width="305" height="90" fill="#f8f3df" stroke="#806c25"/><text x="627" y="165" font-size="17">Explicit binding + quality</text><text x="627" y="193" font-size="16">{escape(d['threshold'])}</text><text x="70" y="245" font-size="17">Occupancy: exact opaque context</text><text x="600" y="270" font-size="15">{escape(d['mathside'])}</text>'''
 (p/'figures/equipment.svg').write_text(svg('equipment',equipment,'Zone observations and occupancy pass through explicit bindings and quality into a direct-SI screen. No automatic actuator action is shown.'))
 logic=''
 for i,t in enumerate(d['logic']):
  y=70+i*75;logic+=f'<rect x="100" y="{y}" width="750" height="51" rx="8" fill="#eff6fa" stroke="#315f76"/><text x="120" y="{y+32}" font-size="18">{escape(t)}</text>'
  if i<2:logic+=f'<path d="M475 {y+51} V{y+75}" stroke="#315f76" stroke-width="3"/>'
 (p/'figures/logic.svg').write_text(svg('logic',logic,'Ordered direct-SI screening followed by occupancy and retrospective confirmation; missing and unassessed branches remain distinct.'))
 timing='''<text x="35" y="80" font-size="17">Hand times,s</text><text x="245" y="80" font-size="17">0</text><text x="430" y="80" font-size="17">300</text><text x="620" y="80" font-size="17">600</text><text x="810" y="80" font-size="17">900</text><text x="35" y="125" font-size="17">Forward holds</text><path d="M250 120 H820" stroke="#315f76" stroke-width="6"/><text x="295" y="150" font-size="16">300s</text><text x="485" y="150" font-size="16">300s</text><text x="675" y="150" font-size="16">300s</text><text x="815" y="150" font-size="16">0s</text><text x="35" y="193" font-size="17">Raw / confirmed</text><path d="M250 185 H820" stroke="#6b4c9a" stroke-width="7"/><text x="250" y="220" font-size="16">All true: current forward hold meets300s confirmation</text><text x="35" y="262" font-size="16">startup0s • terminal0duration • over3600s gap: zero hold, next streak reset</text><text x="35" y="291" font-size="16">900s total =0.25h; four confirmed samples. Retrospective, not online latency.</text>'''
 (p/'figures/timing.svg').write_text(svg('timing',timing,'Four all-fault rows at0,300,600,900seconds have forward holds300,300,300,0. Each is confirmed under the300second retrospective policy; total counted duration is900seconds.'))
# Pin authored basis without importing any candidate.
pins=[]
def pin(p,kind,locator):
 b=p.read_bytes();pins.append({'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'basis':kind,'locator':locator})
for name in ('catalog.py','kernels.py','engine.py','gates.py','results.py','numeric.py','quality.py','weather.py','parameters.py','source_result.py'):
 pin(base/'source/canonical_zone3'/name,'unexecuted-owned-source',name)
for name in ('CONTRACT.md','HAND21.json','WEATHER-AUX-QUALITY-HAND6.json','WEATHER-OPERATION-WORKSHEET.md'):
 pin(hand/name,'oba-original-independent-hand-contract',name)
original=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/docs/evidence/openfdd-sensor-sweeps-source-hand-20261217/_generated/upstream/open_fdd/rules/cookbook_catalog.py')
pin(original,'open-source-code-MIT','OpenFDD16b cookbook1493-1528/2712-2741')
(out/'AUTHOR-BASIS.json').write_text(json.dumps({'status':'UNPUBLISHED_ORIGINAL_DOCS_ONLY','licence':'CC-BY-4.0','sourceManifestSha256':'a9bd339222a3f6bc401e60331f9974f7c0f9246b5fb49dc3ffb6d28deb8409da','handsUnchanged':True,'sources':pins,'publicSource':url,'rules':[d['id'] for d in items]},indent=2)+'\n')
