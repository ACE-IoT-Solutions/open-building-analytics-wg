# Supply and mixed-air disagreement during free cooling

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

FC08 compares independent trailing SAT and MAT means after subtracting the documented
positive supply-fan rise from SAT. The absolute residual must strictly exceed the root
of the sum of squared SAT and MAT allowances. Defaults are300s independent windows,
SAT allowance1K, MAT allowance3K, fan rise1K and1800s persistence. Supplied diagnostic
state2 establishes free-cooling applicability; no damper or cooling-command inference
is performed in this kernel.

## Both directions and the combined threshold

The comparison is two-sided: corrected SAT may be too warm or too cold. Equality with
the RSS threshold is healthy. Adding the two allowances or using their maximum gives
different answers and does not implement the published expression.

For exact hand boundaries, the vectors override allowances to3K and4K, yielding an RSS
of exactly5K. With MAT20°C and fan rise1K, SAT26°C gives residual5K, healthy equality;
SAT27°C gives6K, fault. SAT16°C gives residual−5K, also healthy equality; SAT15°C gives
−6K, fault. These inputs independently distinguish both signs of the absolute value.
A magnitude6K is above RSS5 but below the incorrect arithmetic allowance sum7.
A magnitude4.5K is above the incorrect maximum allowance4 but below the correct RSS5.

The default1K/3K allowances produce sqrt10K. The no-overrides case stays away from its
irrational boundary: a residual7K is clearly greater. No floating-point approximation
was used to invent a strict equality oracle at sqrt10.

## Placement and structural scope

Bind the own-AHU supply/discharge temperature and mixing-box temperature. The public
placement convention assumes SAT downstream of the supply fan. The positive fan rise
is subtracted from SAT in this equation. A fan outside the bound MAT/SAT measurement
pair may justify an explicitly commissioned0K correction with documented provenance;
no sign or correction is inferred from the numerical observations.

Omit FC08 if MAT is structurally unavailable, as the public row states. A missing MAT
sample is unknown evidence and never proves structural absence. This rule needs no coil
entering/leaving sensors. Do not invent a blanket omission when a heating or cooling coil
is absent; the real topology and supplied diagnostic state are explicit bindings.

## Independent histories and current validity

SAT and MAT windows are independently configurable. A complete SAT mean cannot substitute
for an incomplete MAT mean, and each current required sensor must still be finite even
when its historic mean is known. A missing SAT hold creates a hole in SAT history only;
MAT history remains intact, and conversely. No artificial temperature magnitude clamp
or new separation-eligibility guard is introduced.

Unknown/unsupported state and missing nonsmoothed mode evidence preserve both banks.
Unknown state contributes active but uncovered running time; known unsupported state is
excluded from active assessment. Both clear confirmation. Fan false/unknown and oversized
gaps reset the banks and startup origin. A healthy equality breaks the true streak while
remaining covered.

## Sources and variants

Public Addendum u §5.16.14.5/.6(a), Table.7 and Table.8 FC8 establish inputs, independent
averages, defaults, placement, RSS expression, state2 and MAT omission. Controls follow
.11(b), .14 and .15. Addendum p physical PDFpage12 corroborates the FC8 equation/state;
its placement footnote is on PDFpage11. This original teaching prose reproduces no
licensed table or clause text.

Pinned Open-FDD commit16b34032255f76fc4ff527c094c1b63f6f7085bd notebook FC8, cookbook
fc8, native SQL fc8_sat_mat_econ.sql and registry FC8 agree on the RSS/sign structure but
use current temperatures, command-based economizer/cooling gates, both errors0.638888889K,
fan rise0.305555556K and600s confirmation. Those artifacts are a named variant, not an
expected-output oracle. LBNL MovingAverage/TrueDelay supplies independent operator context,
not a native FC08 predicate or placement oracle.

The approved isolated dimensional checker tracks squared dimensions through multiplication
and halves exponents under square root. It is used only for typed presentation, never for
numerical expected-value evaluation. The card's authored LaTeX matches presentation analysis.

## Worked hand example

The `fault` case uses explicit zero windows and allowances3K/4K to isolate timing. SAT28°C,
MAT20°C and fan rise1K give absolute residual7K, above RSS5K. At0/60/120/180s raw is true.
With120s confirmation, confirmed is false/false/true/true; active and covered time are180s,
and only120..180 contributes60fault seconds. The final point holds no forward duration.

The independent-history counterexamples change current SAT or MAT at300s while the prior
300s mean still describes the held history. Those cases remain faults at300 and360 even
though substituting the current changed sensor would incorrectly make the residual1K.
The unequal-window example completes SAT60s before MAT120s, and checks that assessment
waits for both actual histories rather than sharing one bank or one warmup timer.

## Temporal controls and vector provenance

The common proof, bounded-gap, optional startup, latest-group-mode suppression, persistence
and bounded commissioning stages apply. Only test start/expiry and mode expiry strictly
inside eligible original intervals create held-input control events. Ordinary confirmation
or startup deadlines do not invent samples. Output series retain original rows; expanded
intervals determine summary duration. Future mode evidence remains normalized missing
through virtual events until a fresh original row supplies valid evidence.

Commissioning overrides mode suppression and persistence only, never proof/state/current
validity, window completeness, startup, or the source comparison. It cannot turn healthy
RSS equality into a fault.

All76 vectors were authored as literal inputs, expected arrays and interval totals before
native FC08 code. All seven kinds are represented, including exact two-sided RSS boundaries,
independent changing means, role-local missing holes, nonzero streak resets, controls,
coverage floors and no-overrides published defaults. No native or AST evaluator generated
expected output. Independent review and structural validation are separate from native
conformance. The card remains draft and all native implementation statuses are absent.

## Investigation

Verify calibration, mixing-box averaging, timestamps and exact own-AHU sensor bindings.
Document fan placement and the commissioned correction. Verify supplied state2 through the
classifier/topology boundary. Investigate unintended heating/cooling only after measurement
evidence is sound; this alarm alone does not identify a failed coil or establish energy loss.

## Supplemental arithmetic-domain review after initial native implementation

The original76 pre-native vectors and their recorded hash remain historical evidence.
Two additional hand cases were authored after initial native implementation exposed a
finite-input arithmetic gap. SAT±1e308 and opposite-sign MAT∓1e308, with literal
left-associated SAT−fanRise−MAT, exceed finitef64 magnitude. Both directions return unknown
raw/confirmed, not an infinity fault or a database exception. No reassociation, clipping or
arbitrary input-magnitude limit is introduced. With0/60/120s, running state2 and zero windows,
active120s/covered0/fault0 gives no_coverage. These two supplemental expectations were
independently hand-derived, not generated from native output; the corpus now has78 cases.

## Sample-by-sample worked vector

This table transcribes the frozen, independently authored `fault` vector; it is not
output generated by an evaluator. The governing arithmetic and timing are derived above.
All source observations and overrides remain downloadable with the vector.

Parameter overrides: `{"confirmationSeconds": 120, "mixedAirError": 4, "mixedAirSmoothingSeconds": 0, "supplyAirError": 3, "supplyAirSmoothingSeconds": 0}`.

| UTC timestamp | Observed inputs (canonical units) | Raw | Confirmed |
| --- | --- | --- | --- |
| 2026-01-01T00:00:00Z | discharge_air_temperature=28; mixed_air_temperature=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | discharge_air_temperature=28; mixed_air_temperature=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | discharge_air_temperature=28; mixed_air_temperature=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | discharge_air_temperature=28; mixed_air_temperature=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |

Frozen expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.
