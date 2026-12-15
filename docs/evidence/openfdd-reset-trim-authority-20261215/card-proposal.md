# RESET/TRIM frozen source authority and card proposal

Status: source-derived authority frozen before candidate inspection or handcase import.
Canonical cards remain draft; source review does not verify a native target.
Rules are educational reference screening logic, not commissioned controls.

`custody.json` pins every byte of the source-only execution packet and four additive
normative overlays in `_generated/`. Packet inventory SHA256 is
`5d19a667dd6f2d7c489f473282f735c944ee7497ddf55e9586f9031b034048a8`.
Preserved source witnesses are retained verbatim with OpenFDD MIT and PostgreSQL
notices. No licensed ASHRAE documents are included. Exact PostgreSQL COPYRIGHT
is the license overlay's COPYRIGHT file; its first-copy transport remains preserved.

SQL, tuner controls and renderer at OpenFDD commit
`e75c9d7be19bb030a7c84059e1121e35b52fe198` establish screening operations.
PostgreSQL17.12 commit `702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85`
establishes float/numeric arithmetic, NUMERIC display and reached execution errors.
ABI.md, EXECUTION-ERRORS.md and all four overlays are normative bounded-interface
clarifications. No source oracle execution or candidate inspection informed this proposal.

Canonical identities are openfdd.reset-1 / openfdd.trim-1 with source RESET-1 / TRIM-1.
Pipeline is exactly resetTrim: {profileId: openfdd-reset-trim-pg17.12-fixed-v1,
sourceId: RESET-1|TRIM-1}, procedural logic, specVersion0.4.0 and status draft.
Root approved this fixed dedicated branch and qualified request-count role on
2026-12-15. The complete profile/source/canonical triple must match. All six
initial target declarations are null-path not_implemented. Separate production
admission is required; shared dispatch must have no generic evaluation fallback.

poll_seconds is an explicit separate ABI field, finite >=1, supplied as300 by
default callers. It is not a card tuner or hidden polling parameter. Source tuner
names/defaults/bounds stay exact, including confirm_min15/30 minutes, percent
RESET slope25, and confirm_min*60 performed once in binary64. Numeric controls
reject bool and nonfinite values, preserve renderer alias/new-key precedence,
retired-key order and insertion-order errors. No step snapping or epsilon is added.

Bindings are own AHU, one site/tenant/cadence. RESET uses current discharge
setpoint and own intake temperature; measured SAT/weather cannot substitute.
TRIM uses measured discharge static pressure and already-derived nonnegative
numeric request count. Pressure setpoint cannot substitute. Fractions are admitted;
aggregation, missing-box policy and per-VAV control remain upstream responsibilities.
The physical card requires requests although source registry marks them optional:
SQL requires both measurements non-NULL for raw. Row missing keys still mean SQL
NULL; physical binding completeness is distinct from row eligibility. Resolved
operating proof comes from own status/command/feeding equipment upstream. Fan
status and command are separate binary roles, never speed percentages. Synthetic
fractional run/fan values are only numerical threshold discriminators.

RESET proof gate enables at require_run_proof>=.5; current proof threshold is>.05.
Fan status wins over command per row; both absent inhibit raw. The strict residual
is abs(setpoint-(reference SAT+(percent slope/100)*(intake-reference OAT)))>reset_err.
Slope divides in NUMERIC before binary64 mixed arithmetic, preserving operation
order. RESET global skip requires any fan evidence even when proof is disabled;
active requires fan presence, including a known stopped fan.
TRIM known stopped status or fallback command inhibits raw, but absent both permits
it. Raw requires non-NULL measurements, pressure>duct_hi and requests<=request_lo.
TRIM active ignores fan. Missing measurements may contribute active/covered time.
Neither template has a startup delay. No pandas parity is asserted: pandas uses
ratio slope.25 and whole-column fan selection; its full runner adds startup300s.

Forward holds sort per equipment and trace maps to original request order. Final,
nonpositive and >3600s intervals hold zero; only >3600 marks gap. Equal3600 counts.
Raw transitions or prior long gaps restart streaks. Confirmation includes current
hold and compares >=confirm_min*60, counting the whole confirmed hold without
backfill or partial credit. Summaries use original SQL final SELECT with exact
NUMERIC text/trailing zeros and SQL NULL; never derive percentages from hours.
Keep exact microsecond clock arithmetic before trace-only binary64 projection.
Reached source float errors return fixed source_execution_error SQLSTATE22003
without partial output. Shape key-set errors point at the containing object.

No expected math is generated here. After this freeze, independent hand cases and
execution controls may be copied literally without recalculation. Preserve their
membership and all expected bytes. Conformance evidence and regression tests do
not establish commissioned field applicability, healthy equipment or pandas parity.
