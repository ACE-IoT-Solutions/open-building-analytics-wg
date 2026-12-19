# zone-temp-sp: canonical screening proposal

## 1. Plain description
This rule screens occupied zone observations for a sustained deviation. It uses the explicit canonical quantity and preserves skipped/missing states separately from a healthy result.

## 2. Why it matters
Sustained deviation can reveal unmet load, sensor bias or control limitations; this screen is not a thermal-comfort calculation or a control sequence. No health, energy-savings or regulatory quantitative claim is made.

## 3. Applicability
Explicitly commissioned zone/VAV/heat-pump/baseboard input scope; RH also supports the pinned AHU context. Occupancy is conditional and modeled from its own opaque point/calendar contract. No global equipment run proof is inserted. Off, absent-occupancy, missing-required and insufficient-coverage branches retain their pinned statuses. A PASS with missing RH means no detected RH fault in this screening contract, not proof of comfort.

## 4. Inputs and units
Zone temperature plus commissioned setpoint evidence. A shared setpoint or separate heating/cooling targets follow the pinned band-selection contract. Canonical CO2/RH are unit1 ratios, temperature degC and temperature differences K. Bindings declare column,canonical unit,carrier and any sourceUnit conversion; no magnitude guessing. Optional evidence is consumed only if physically present. Registry local zone_comfort_* IDs map explicitly to native logical binding keys in spec/zone-comfort/v1/role-bindings.json. Existing upstream role definitions are unchanged.

## 5. Governing math and symbols
Raw test: `T > S + d or T < S - d` while the conditional occupancy gate is active. Equality is not a fault. T is the declared measurement; H/L are high/low ratio thresholds; S is the commissioned setpoint and d the positive worked-example temperature difference. The installed named implementation preserves its complete pipeline, not an isolated predicate substitution. Card math and diagrams carry the same strict comparisons.

## 6. Equipment, logic and timing diagrams
The three original SVGs in figures/ show the commissioned sensor boundary, strict predicate after semantic/gating stages, and the exact fault-hand completed holds. JSON figure descriptors retain portal download links and basis. Original source math is cited; no licensed figure or table is reproduced.

## 7. Parameters and configuration
Rule threshold default: 2.777778 K; worked case2 K; confirm_seconds300 s, startup_seconds0 s, minimum_active_coverage_pct5%, min_valid_coverage0.5. These are the explicitly versioned canonical proposal defaults, not an assertion that all upstream defaults match. Numeric admissibility follows the native finite-binary64 contract; no narrower operational cap is invented. Commission sites separately. require_occupied=true and require_operational_gates=true are actual Boolean configurations. Optional occupancy_schedule and zone_band retain their pinned structured contracts; weather merge/quality flags are explicit API Booleans, not numeric substitutions. Direct seconds avoid a minutes roundtrip. Full defaults/allowed configuration names are pinned in parameter-contract.json.

## 8. Worked fault vector
Four occupied samples at0,300,600,900 seconds. Each hasT=25. The commissioned setpoint is22 degC and tolerance2 K, so25>24 at each sample. Raw and confirmed masks are [true,true,true,true] with confirmation300 seconds; completed forward holds are [300,300,300,0] seconds. Confirmed duration900 seconds is0.25 hours and100% of active completed time. The final row contributes no future duration.
The exact downloadable fault request,complete19 and typed-sidecar authority are linked by hash. The arithmetic is independent hand evidence; generated expected values or candidate outputs are not substituted.

## 9. False positives, limits and tuning
Sensor drift, misplaced sensors, occupancy assumptions and station mismatch can create misleading alerts. Physical quality cleanup is optional, while semantic nonnumeric/nonfinite values remain unknown even when cleanup is disabled. Quality annotations are evidence, not an automatic sensor repair. General calendar/weather/provider and commissioned-domain coverage remains open; original Source-unit epochs are separate. Internal W1/W2weather and W4semantic sidecars absent from the actual API return remain outside the recorded auxiliary comparison scope.

## 10. Likely causes and next checks
Compare the measured temperature with an independent reference. Check the commissioned setpoint/band, schedules, airflow or hydronic delivery and local loads. Review the raw and confirmed masks, gate source, quality reasons, completed holds and actual typed plot units before acting.

## 11. Variants
VPACC temperature CUSUM accumulates signed deviations with its own state and calibration contract; this rule uses instantaneous strict bands followed by elapsed confirmation. The preserved Source43 profile and full61/raw94 epochs use their own original units,operands and runtimes. Direct canonical predicates do not roundtrip through Source ppm/percent. The separately acquired weather40 observations support only the17 exact matched operand rows, not general provider equivalence.

## 12. Provenance and licence
Basis open-source-code: Open-FDD16b34032255f76fc4ff527c094c1b63f6f7085bd cookbook_catalog.py,runner.py and the named zone twins, pinned in bundled source5. Basis oba-original: immutable hand-freeze3 HAND21 plus WEATHER-AUX-QUALITY-HAND6; card direct-SI policy and original prose/SVGs. Code MIT; teaching is original OBA content under repository policy. Educational reference screening logic, not commissioned controls.

## 13. Implementations
All global language capabilities remain not_implemented/pathnull. Python's named profile is declared implemented and unverified as a source candidate; distinct installed-artifact manufacture and public qualification remain pending. Earlier private Source5 thirty whole-record observations remain separate algorithm evidence and do not establish this installed carrier/display boundary or other languages. Default SDK run and browser examples remain unavailable. The named Python API returns actual full19/Series storage; no positive installed37 results or verified capability are claimed before that campaign.

## 14. Vectors
Seven minimum kinds per rule: healthy,fault,boundary,missing,gap,gate_off,irregular. The six supplemental weather/quality/fan hands remain separate exact original authority records, not replacements for missing kinds. Typed request/expected JSON downloads preserve carrier tags,negative zero,indices and dtypes; no dummy CSV is manufactured. Later installed reports must cover exact membership and use current artifact provenance; no prior report is restamped.

The explicitly approved canonical display addendum projects admitted Boolean signal states to a separate float64 display1/+0, keeps finite numeric bits/negativezero, and gives derived motor-on actual unit1 metadata. Raw/admitted carriers and Source5 plotting remain unchanged. Seven new independently frozen stage/full19 controls are separate from the original27/30 proof; no installed execution of them has occurred.

Approved authored canonical display policy maps admitted Boolean signal states to separate float64 display1/+0, preserves finite bits/negativezero, and stamps newly derived motor-on actualunit1 metadata. Raw/admitted carriers and Source5 plotting stay unchanged. Seven new independent stage/full19 controls are separate from old27/30 proof; no installed execution occurred.
