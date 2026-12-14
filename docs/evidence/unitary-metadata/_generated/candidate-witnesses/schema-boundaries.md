# Future additive schema boundaries

These are requirements for a separate future family schema, not schema definitions.
APAR0.4 remains a separately owned draft. Do not reuse pipeline.apar/aparOperand,
APAR occupied-only proof, mode5 meanings, EWMA, resets or timing clocks. Neither
canonical0.2 nor Source0.3 is changed. Candidate property spelling is nonnormative.

- Reserve distinct FCU/SZ family and context identities. FCU normal1/2/3 and
  known-other4 are not the existing MZ1..5 meanings. SZ uses explicitly qualified
  common-OA topology and dynamic/constant minimum endpoint with ambiguity detection.
- Coil presence is a tagged installed-command versus absent configuration union.
  Installed needs an explicit current command; absent forbids one. Do not implement
  absence as a fallback for null/invalid measurements. Structural condition omission
  and present-input missingness are different output reasons.
- Own operation proof has explicit numerical0/1 ingress. Existing role inventory
  labels supply-fan status boolean; do not silently redefine that role or pretend
  a new numerical status contract already has upstream grounding. A schema must
  distinguish a documented adapter from the existing role's type and forbid
  command/occupancy/temperature fallback. No exact new ontology term is asserted.
- State supplied/derived binding needs family policy provenance. The derived
  classifier requires current H/C/OA evidence as applicable. Supplied state cannot
  fill required predicate commands. Commands are finite percent0..100; source
  controller fractions need an explicit scale adapter.
- Uniform60s supplied observations are an explicit admission policy. Missing
  grid steps are excluded gaps, not interpolated inputs. Window lengths, sampling
  cadence and timer events are separate concepts. Initial adjustable per-point
  sampler capability is absent.
- Each condition has its own numerical0/1/unknown alarm-suppression input. Capture
  raw, unsuppressedConfirmed, public confirmed and actual suppression separately.
  Active includes applicable running suppression time. Covered/fault are reportable
  only. Suppressed-only known context yields operator_suppressed even with actual
  hidden predicate failure; unknown proof/context/reportability still outrank.
- SZ6 needs tagged thermalRatio/airflowStation, and measured/derived total-flow
  bindings. The inactive fraction method introduces no extra current-only roles.
  R/O/M bank source columns remain required when structurally installed. Shared
  guard and each OR branch have independent current/processed readiness. Do not
  put all role names into a single blanket all-current-present gate.
- Station method permits structural MAT absence with unknown distance branch.
  Station true plus known guard can fault; station false plus unknown distance
  cannot be healthy. A current MAT hole differs from structural absence; a ready
  old mean does not repair that current hole. No method fallback, clamping or
  hidden epsilon. FS0..100 and MaxCoolSpeed(0,100] domains are explicit.
- Distinguish heating/economizer SAT target from cooling SAT target for SZ13.
  FCU's current own supply target is its own role, not an automatic SZ alias.
- Coil reference stations require physical path/geometry qualification and explicit
  included fan heat. Existing reference-station roles are not exact S223 ports.
  Sensor allowances are commissioned or inherited from the actual bound sensor;
  no universal dedicated-sensor1K default is invented. Family nominal fan0.5K is
  separate from whether the selected pair includes that heat correction.
- Structural omission, unknown context, ambiguous context, input ineligibility,
  arithmetic unavailable, sampling refusal, operator suppression and ordinary
  warmup must remain distinguishable. Output tags/diagnostic names in this evidence
  are concepts only; the additive schema must settle actual representation without
  changing the literal truths and held-time totals.

The existing canonical schemas must reject unknown family fields rather than
silently ignore them. Future additive schema work needs positive/negative shape
controls and exact old-card/schema-regression proof before admission. These19
candidate packages have no implementations or live capability claims.
