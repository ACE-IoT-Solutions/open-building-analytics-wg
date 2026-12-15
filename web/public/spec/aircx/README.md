# Completed-window AIRCx metadata

`oba-aircx-pnnl27338-corrected-v1` defines 17 draft educational screens for airside,
economizer and hot-water groups. The readable metadata version is 0.4. Python and Rust
provide handwritten native completed-window batch implementations. Other target
availability remains explicitly declared by each card. Existing canonical and faithful Open-FDD profiles keep their
own numerical contracts.

## Authority and reviewed scope

PNNL-27338 February 2018 supplies the source processes. The named OBA policy
resolves the documented figure/prose conflicts and explicitly defines missing
observations, clocks, collectors and output qualification. Original source pins
and the conflict ledger are in `../../docs/evidence/aircx-full-source-review/`.
These are screening definitions, not commissioned controls, auto-correction,
energy estimates or proof of compliance with an adopted code.

The independent pre-native review read all 454 hand cases and 174 coverage-ledger
qualifications. Its authority is original corpus c28f5045, the reviewed
sensor-prefix input correction 9cc825f3 and the presentation-only editorial
annotations 25202a54. The original defective input and historical prose remain
archived; no expected output was regenerated. The definitive independent peer
is b11bb989. This source/manual review does not claim numerical execution.

## Binding and arithmetic

Read `registry.json`, `condition-index.json`, each condition definition and
`parameter-contract.json` alongside the binding/input/output schemas. Qualified
cohorts have fixed nonempty member inventories and explicit physical provenance.
All required members participate in declared order. Role availability cannot
establish units, equipment ownership, operation proof or commissioning.

Canonical measurements are Celsius, Pascal, percent or numeric status. Convert
per member to the named source units before current cohort aggregation:
Fahrenheit `(C * 1.8) + 32`, difference Fahrenheit `K * 1.8`, air pressure
`Pa / 249.08891`, hot-water pressure `Pa / 6894.757293168`. Round binary64 after
each primitive, then sum in declared member order and chronological row order.
No clipping, point dropping, reassociation or interpolation is authorized.
Defaults follow the same inverse-SI then forward-wire path as overrides; preserve
real round-trip differences. Finite underflow is allowed; nonfinite attempted
arithmetic is qualified unavailable, never a healthy infinite comparison.

## Clocks and distinct collectors

Inputs carry exact UTC text or decimal integer microsecond strings. Calendar
resources are pinned to IANA 2025b. Positive irregular links through 300 seconds
are accepted with equal sample weight; larger gaps reset affected banks. Air
ordinary collection checks the old bank before current append, after its own
startup. Hot-water and economizer collectors append before readiness checks.
Their counts, maximum spans and parameter scopes remain distinct.

Both economizer sensor collectors run before downstream assessment. Independent
failure latches and expiring positive qualifications are not G36 confirmation.
Daily completion occurs only at an observed local-date transition, before the
new row's evidence. EOF keeps a pending date; it never manufactures midnight.
Read the named files in `policies/` for quality precedence, optional-target
isolation, sensor exposure and serialization. `policies/root-serialization/`
contains explicitly identified OBA decisions for previously uncased corners.

## Completed-window output and read-only teaching

The ten-field completed output has selected completed records, observation
eligibility, pending state, real aborted banks and parameter evidence. It has no
raw/confirmed series or fault-duration summary and is not a SourceSummary.
Bounds describe actual accepted samples. Missing, unavailable and skipped
comparisons remain distinguishable from known pass/fault.

Examples preserve literal row/repeated-block inputs and completed-output objects.
Selecting one in the portal reads stored evidence only. `annotations.json`
separately explains 25 historical prose corrections; downloads preserve that
original prose. Vector custody records pin every operative case and expected
file, including the one explicitly reviewed input correction.
