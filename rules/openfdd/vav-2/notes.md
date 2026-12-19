# Night setback temperature screen

## 1. Plain description
This screen asks whether a zone marked unoccupied stays above a setback-high temperature. The default is20°C. It can point an investigator toward a schedule, sensor, heat source or unexpected load. It does not identify a failed valve, certify comfort or prove wasted energy.

## 2. Why it matters
Heating setback is intended to allow a lower temperature when the zone does not need occupied comfort conditions. A persistent warm observation can be useful evidence when heating is expected to back off. Summer weather, solar gain and equipment loads can keep a zone warm without a control fault. Interpret the screen alongside the building's actual intent.

## 3. Applicability and operating conditions
Bind temperature and occupancy to the same terminal zone. The pinned Source rule lists VAV, other-zone, heat-pump and baseboard contexts; the observed authority here exercises the VAV context. Its outer operational gate is `always`: fan-off is not a reason to discard a night observation. Unoccupied truth is an input to the predicate, not proof that every upstream machine is off. This is educational reference screening logic, not commissioned controls.

## 4. Inputs, roles and units
The proposed owned card roles are `terminal_setback_zone_air_temperature` in°C and opaque `terminal_setback_occupancy_status` in unit1. Celsius is SI under project policy. Their explicit Source columns are `zone_air_temperature` and `occupancy_status`; no prefix stripping, station guessing or unit guessing is allowed. The existing VPACC temperature role remains unchanged.

The Source helper for an absolute temperature parameter returns `float(value_c)` and ignores frame-unit attributes. It does not convert Kelvin or Fahrenheit. Supply Source-profile observations and `setback_hi` in°C. The withdrawn Kelvin idea is preserved as unexecuted design history; no Kelvin data transformation, new adapter or math variant is part of this card.

## 5. Governing math
Let `U` be the original unoccupied predicate, `T` the numerically coerced nonmissing zone temperature and `H` the resolved setback high. Raw fault is `U AND T>H`. Equality is not a fault.

Unoccupied text is trimmed/lowercased and compared with the pinned set: unoccupied, unocc, off, false, night, standby, setback or no. Numeric occupancy at most0.05 also satisfies `U`. The first present occupancy alias wins, even if a later alias has useful values; the actual public carrier/rename stages remain part of the implementation. No occupancy calendar is silently inferred.

## 6. Original diagrams
The equipment figure shows the two own-zone observations and the absence of a fan-proof requirement. The logic figure separates quality handling from the raw predicate. The timing figure shows actual retrospective forward holds at the900-second default. These original SVGs illustrate the rule; the portal does not evaluate them.

## 7. Parameters and configuration
Card SI metadata names a20°C setback high and900-second confirmation. The named Source API retains original parameter names: `setback_hi=20.0` and normalized `confirm_min=15.0`. Catalog import finalization changes the initially constructed5-minute slider default to the rule's declared15minutes before lookup. There is no pandas300-versus-SQL900 default disagreement.

An explicit override `params_by_rule={"VAV-2":{"confirm_min":5.0}}` resolves300seconds. It is a new override example, not a repair of the preserved failed default hypothesis. UI slider ranges are not extra Source API clamps. The actual configuration retains source kwargs, including equipment/context, nominal poll seconds, optional weather, operational gates, weather merge and quality flags. Global/canonical SDK routing remains unavailable; the field map is metadata, not a new mandatory binding object.

## 8. Worked fault vector and timing
The minimum fault example uses numeric unoccupied occupancy0.0 and21°C at offsets0,300,600,900seconds. Raw flags are all true. Eligible forward holds are300,300,300,0seconds. The true-streak cumulative evidence is300,600,900,900; confirmed flags are false,false,true,true. The flag attached to time600 includes its forward interval to time900. This is retrospective batch evidence, not an alert already known at time600.

The confirmed duration is300seconds:0.08333…hours, published as0.08hours. Covered duration is900seconds, so fault percentage is33.33. The last confirmed row adds one confirmed sample but no elapsed duration. Status follows confirmed sample count, so do not infer status from rounded hours alone.

## 9. Missing values, gaps and quality
An absent or entirely-null required temperature/occupancy role produces the Source missing-role skip; the fact that occupancy also appears in optional metadata does not make it optional. A bound null cell is different. In the missing vector, null occupancy and null temperature each make raw false and break the true streak.

Only a positive forward interval at most3600seconds contributes time. A3601-second gap contributes zero and resets the following row's streak. The final observation always has zero future hold. Nominal poll seconds do not replace actual datetime intervals.

Quality is assessed in both branches. With `apply_quality=True`, the Source status quality vocabulary does not accept the raw predicate's `night` or `occupied` spellings. With qualityFalse, those raw labels remain available to the predicate, but their NON_NUMERIC quality reasons and confidence remain in the result. The seven minimum vectors use Source-admitted numeric occupancy with qualityTrue. Raw-label qualityFalse and the five-minute override are supplemental; do not rewrite their quality metadata to look like the numeric branch.

## 10. Investigation and false positives
Check occupancy meaning, schedule intent, sensor placement/reference and zone association first. Inspect trend chronology and both raw and confirmed masks. Then inspect heat delivery, internal loads and outdoor conditions before inferring a stuck device. Do not tune a threshold simply to remove an unexplained alert, and do not treat a PASS with missing evidence as a proof of healthy operation.

## 11. Variants and output interpretation
Pandas and SQL both default to900seconds. Their output contracts differ: Source pandas publishes status, counts, metrics, quality, notes, fingerprint and evidence with rounded hours/percentage; SQL publishes aggregate values with unrounded hours and NULL percentage at zero covered time. Timestamp ordering, numeric parsing and broader provider domains need their own authorities. No equality tolerance or default harmonization hides these distinctions.

The native named path must return its actual `TerminalSetbackResult`, with a separate16-field `to_dict()`. Actual raw/confirmed/plot Series and index/provider/dtype/scalar bits remain observable. Source class labels in the oracle are historical facts, not names to forge on native classes. String/object occupancy plots must not be forced into an unrelated float display policy.

## 12. Provenance and licence
Code basis is Open-FDD commit16b34032255f76fc4ff527c094c1b63f6f7085bd: cookbook predicate/occupancy/catalog-finalization, runner and base confirmation/publication owners. Source code is MIT-attributed. This prose and the three SVGs are original project teaching material under repository terms; no licensed standard clauses, tables or figures are copied.

Complete expectations come from independently reviewed original observations: one retained healthy900 prefix plus14 new corrected observations. The first campaign failed only its mistaken300-second hand assertion; it was not relabeled passing and its healthy call was never replayed. Requests, full16 outputs and typed sidecars remain byte-exact to the accepted15-case authority. Separate direct-C raw-only hand examples support teaching without inventing complete canonical outputs.

## 13. Implementations and availability
All default/global language capabilities remain not_implemented, and the named Source profile is also declared not_implemented in this proposal. The public subpackage design is `open_building_analytics.terminal_setback.evaluate_terminal_setback`; it is not a private evaluator or a top-level SDK bypass. A later coherent handwritten source/physical manifest may propose implemented/unverified named availability. Only actual maintained artifacts and native public comparisons can establish qualification. Original oracle passes alone establish neither native execution nor report credit.

Shared registry/schema/role admission, physical ownership and current report freshness remain held. This card does not modify the Zone kernels, bless a changed global SDK or restamp Zone27. Other languages, arbitrary frame/provider/numeric domains, packaging and release actions remain separate work.

## 14. Vectors and reproducibility
`vectors/` contains exactly seven minimum numeric/default-quality Source examples: healthy, fault, boundary, missing, gap, gate_off and irregular. `supplemental-source-vectors/` contains the retained healthy/raw-label branch, the six other raw-label examples and explicit five-minute override. The vector map preserves which result belongs to each epoch;15 logical examples are not one passing15-case process.

Each Source request and expected file is an exact accepted authority copy, including full16 and actual typed raw/confirmed/plot/index sidecars. No dummy CSV is manufactured. The seven `canonical-raw-hand/` files are independently authored direct-C predicate examples only; their complete temporal and output expectations are absent, not silently borrowed. They do not introduce a unit adapter or native qualification. Future public qualification must freeze the actual source/runtime/constructor/commands and compare whole results before making an availability claim.
