# Python

Python package and preserved legacy API (PY / F).

## Catalog and batch profiles

The catalog includes canonical rules, the separate pinned
`openfdd-postgres-16b34032-v1` source profile and APAR definitions. Native Python
supports canonical 0.2, Source 0.3 and the explicit APAR 0.4 policy. Check each
card's declared capability before execution; a definition alone does not establish
fresh conformance evidence. All three branches execute through
`open_building_analytics.run`. Source dispatch precedes canonical preprocessing
and implements the pinned semantics in native Python without a PostgreSQL subprocess.

Source results add `profileId`, exact nullable decimal `sourceSummary` strings,
and captured `sourceExecution` evidence. Numeric diagnostics remain numeric
series; literal types, override keysets, exact microsecond clocks, operand
provenance and suppression counters are separate typed evidence. Existing
canonical result JSON is unchanged. Source semantics are retrospective and
batch-only; they must not be interpreted as canonical streaming alarms.

Use `source_profile.read_source_csv(path)` for Source CSV transport; it retains
UTC text and reserved equipment_id labels before numeric role parsing. Distinct
labels, including `01` versus `1`, are refused by the native one-equipment guard.
The canonical numeric CSV loader retains its previous behavior.

Source input may retain UTC text or exact microsecond coordinates. Original-row
plotting coordinates are included only when a unique binary64 second coordinate
round-trips to the exact clock. The native source API supports a broader clock
domain than browser typed arrays. Unrepresentable arithmetic or unsupported
input/profile shapes produce typed errors, not fabricated unknown assessments.

Declared unavailable targets stay excluded from their conformance selector;
a claimed capability without a kernel must fail. A definition or native
implementation status does not by itself establish fresh conformance evidence.

## VPACC requires a full batch and explicit commissioning

Use `evaluate_vpacc(rule_id, frame, params=None, vpacc_binding=binding)` for the
three fixed VPACC channels. The original DataFrame index supplies exact UTC
observations; `equipment_id` and each channel's canonical role columns are required.
Bind occupancy encoding, qualified hardware/thermal path and every commissioned
statistical field explicitly. Calls start fresh state, use the supplied 60-second
grid and exclude the first continuously occupied hour. No assessment-data fitting,
baseline fallback, interpolation or final future hold is introduced.

The result retains policyId, nullable raw/confirmed, signed upper/lower chart
diagnostics and held summary durations. `VPACCError` exposes an admission `code`
and JSON Pointer `path`. Public card availability is checked before caller inputs;
generic `run` directs admitted VPACC calls to the dedicated batch API.
`open_building_analytics.vpacc.evaluate_request` accepts an exact JSON request text
or decoded mapping with ruleId/frame/params/vpaccBinding and returns the native
success/error envelope. JSON text preserves numeric tokens until their owned
phase. `python -m open_building_analytics.vpacc` provides the corresponding JSONL
adapter. These are educational reference screening rules, not commissioned
controls or a certification; an instantaneous endpoint alarm creates no future
fault duration.


## APAR requires an explicit binding

Pass the commissioned APAR context as a keyword, separately from numeric parameter
overrides: `run("apar.r04", frame, params, apar_binding=binding)`. The binding uses
`oba-apar-context-v1` for classification and `oba-apar-table-v1` for assessment,
with exact resolved heating/cooling/mixing tolerances, AHU identity, occupancy,
command/end-point sources and supplied-mode provenance where applicable. Supplying
a mode does not supply missing command evidence. APAR modes are independent of
G36 states; neither a state number nor a parameter dictionary replaces a binding.

Use `apar.csv_ingress.read_apar_csv(path)` for CSV transport. It retains equipment
labels and UTC nanoseconds, accepts ASCII RFC3339 UTC text with `T`, `Z` or
`+00:00` and at most nine fractional digits, and parses numeric roles separately.
Date-only, nonzero/unknown offsets, leap seconds and longer fractional tokens are
refused. Datetime projection must preserve exact original order and the exact
60-second adjacency classification; otherwise it raises `APARError` with a stable
`code` and JSONPointer `path`. Raw finite binary64 clocks retain their own coordinate
contract. Each call uses one homogeneous clock domain: pandas UTC `Timestamp`
values (normally a `DatetimeIndex`) or numeric UTC-second coordinates. Mixing the
two is refused. The pandas datetime/CSV adapter requires nanosecond-representable
instants; raw numeric binary64 coordinates have a broader adapter domain. Missing
current measurements stay unknown; canonical CSV behavior is unchanged.

APAR returns the existing five result fields: raw, confirmed, summary, numeric
diagnostics and original-row timeline. The named OBA concurrent-clock policy is
explicitly distinguished from a literal implementation of NISTIR 7365 Appendix 1.
No synthetic timer rows, G36 fallback or numerical AST evaluation is used.
`classify_apar_context` and `normalize_apar_commands` expose the corresponding
current-context utilities. Passing `apar_binding` to another family is a typed
configuration error. Unavailable capability still refuses before input processing.

The fixed six-screen Open-FDD AHU profile uses a separate `screening_binding` keyword:
`run(rule_id, frame, params, screening_binding=binding)`. Its identifiers are
`openfdd.ahu-ducthi`, `openfdd.ahu-satdev`, `openfdd.ahu-simul`, `openfdd.cmd-1`,
`openfdd.dmp-1` and `openfdd.vlv-1`. Bind one equipment identity, canonical role columns and
qualified proof provenance explicitly; optional roles absent from the binding remain null.
Input clocks belong in the DataFrame index and role values use the card's canonical SI units.

For the complete approved UTC-microsecond domain, use
`open_building_analytics.source_screening.evaluate_exact(rule_id, frame, params,
screening_binding=binding)`. It returns the five source-contract fields, including nullable
exact decimal source summaries. Standard `run` adds a plotting timeline and refuses
`unsupported_clock` at `/timeline/timestamps` after native validation when absolute binary64
coordinates cannot preserve every original clock. The exact API retains those valid inputs.
These batch screens use retrospective forward holds and SQL CASE/null behavior, not the
canonical G36 temporal pipeline. A false source screen is not proof of healthy equipment.

## Terminal setback candidate

The named `openfdd-vav2-pandas-16b34032-v1` profile provides
`open_building_analytics.terminal_setback.evaluate_terminal_setback(rule_id, frame,
**configuration)`. It accepts the original DataFrame columns `zone_air_temperature`
in °C and `occupancy_status`, along with explicit equipment identity and polling
configuration. Its default confirmation window is 900 seconds; the source override
`confirm_min` uses minutes. The actual result retains raw, confirmed and plot Series;
`to_dict()` publishes the sixteen source fields.

This implementation is awaiting artifact qualification. The global `run` route for
`openfdd.vav-2` remains unavailable. The card and exact source observations are in
[rules/openfdd/vav-2](../../rules/openfdd/vav-2/notes.md). For an installed artifact,
`make conformance-terminal-setback` requires `OBA_TERMINAL_PYTHON` and a fresh
`OBA_TERMINAL_RAW_OUT` directory. These are educational reference screening rules,
not commissioned controls.
