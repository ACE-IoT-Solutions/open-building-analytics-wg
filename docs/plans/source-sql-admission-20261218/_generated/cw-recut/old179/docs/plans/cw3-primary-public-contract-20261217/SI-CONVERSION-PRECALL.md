# Independent conversion controls before facade calls

No source/native detector calls. The literal decoder admits finite binary64 or
NULL first. Apply each declared operation once in the stated IEEE order; refuse
nonfinite conversion with unit_conversion at the cell path. Underflow to signed
zero is retained, not a fabricated source error. Source-unit adapter is identity.
The reference transcription uses Python built-in binary64 operations/nextafter,
not either candidate's conversion helper; its finite operands/results/bit strings
must be frozen before SI facade execution.

Predeclare positive/negative zero, normal1, smallest positive/negative subnormal,
and largest positive/negative finite for power divide1000, flow multiply1000,
speed/RH multiply100, temperature subtract273.15 and source identity. Exact simple
controls are1W→.001kW,1m3/s→1000L/s,.5ratio→50%,273.15K→+0°C.
Power minsubnormal/1000 yields+0, negative minsubnormal yields-0. Multiplication
of maximal flow/speed overflows and must refuse; Celsius conversion of maximum
Kelvin remains the same representable finite value. These are conversion outcomes,
not detector outcomes or a promise of physical plausibility.

For numeric speed proof, declare canonical .0005 and its immediate binary64
neighbors. Multiply by100 before comparing literal source.05: equality is OFF;
nextdown is OFF, nextup is ON. Never compare canonicalratio to.05 or normalize
magnitude heuristically. Preserve upstream branch order and known-off blocking.

Canonical duration fields use seconds/60 to create the explicitly selected source
minute override; the source stage then multiplies by60 in its original place.
Predeclare900s exact and smallest subnormal s→0; no promise of universal inverse
conversion. The source parameter adapter directly preserves its own minute values.
Canonical minimumActiveCoverage is ratio×100; source minimum_active_coverage_pct
is already percent. Source numeric0.9 legacy-flag physical truncation versus
resolved>=.5 stays separately visible; no Boolean reinterpretation.
