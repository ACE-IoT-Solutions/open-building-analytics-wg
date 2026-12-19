# Unlinked clock core source review — one bounded HOLD

Reviewed a63e01e4 two source modules against exact Source c004 .pyx/.pxd and
preserved source/license hashes. No module imports, constructors, helper/probe/
FDD/native calls or build occurred. This is source architecture review, not
whole-domain qualification or an observed detector mismatch.

`TransitionTable.last_cached_wall` subtracts12h using unbounded Python integers.
Source Localizer.last_trans is int64_t (pinned tzconversion.pxd) and __cinit__
142–144 assigns the threshold there. An accepted prototype sentinel-only table
with has_rule=True has ns threshold-9223415236854775807, outside signed64. Its
signed64 threshold is9223328836854775809, which changes provider/cached route
selection at0. Current599 DATA reachability is not established; this is not a
claim that any previously qualified Source case is wrong. Source table assembly
can leave only the sentinel if recurrence generation/verification contributes
nothing, so before general-core equivalence either preserve exact Source int64
threshold semantics or prove and enforce that trusted-state exclusion. Do not
silently apply a generic epoch-sentinel rule to fix this separate field.

Otherwise bounded source alignment is clear: Localizer transition-sentinel unit
scaling125–132, int64 candidate checks including landing on NaT, left/right
candidate and round-trip behavior624–735, and whole-vector bounds before final
ambiguous/nonexistent selection. Provider fold offsets are obtained in original
order before candidate round trips; one invalid candidate is not conflated with
two invalid candidates. NaT inputs bypass selection. Fixed-vector Source callers
359–389 also reject landed NaT; the shared raw _shift_to_utc itself610–619 does
not, so future scalar-constructor wiring must use the explicit reject_nat=False
route and retain its downstream exception owner as source requires.

Table assembly follows authenticated bytes, separate pure/C stdlib from_file
providers, original before-first offset, historical TTIs, recurrence through2099,
verify-and-drop using+1s UTC probes, old big-bang transition removal, wrapped ns
array multiplication and only transition sentinel preservation during scaling.
Named cached authentication is separate from from_file pickling. No native2
localization, caller-data/provider override or host TZPATH fallback is present.

The Source-compatible provider/calendar/checked unit conversion, accepted-name/
fixed/local resolver, exact error rendering, logical index and output propagation
remain explicitly unfinished. This limited architecture read cannot close those
obligations or authorize component execution. The metadata checker first assumed
a rawBytes field in a reused license record; original script/log are preserved,
corrected license-shape-aware pin verification passes without source changes.
