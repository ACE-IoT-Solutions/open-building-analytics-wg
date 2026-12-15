# Private candidate entry point

The Python entry point is exactly:

```python
evaluate_candidate(canonical_id, frame, params=None, *, economizer_binding, weather=None)
```

Canonical IDs are only `openfdd.econ-1` through `openfdd.econ-6`, mapped to the six
original source IDs in metadata/index.json. Do not add aliases, dispatch other source
rules or read caller-supplied cards. The private candidate uses these trusted definitions;
it does not register a production capability or bypass a normal public API guard.

The Rust equivalent takes the same five logical arguments and returns Result with the
same successful JSON fields. For its standalone harness, a frame object has keys
`timestamps`, `columns`, and optional `equipment_ids`; a weather frame has `timestamps`
and `columns`. Timestamps and each column are equally sized arrays. Equipment IDs, when
provided, are equally sized strings. No implementation from the other language is called.

## History frame

Python frame is a pandas DataFrame whose index supplies the original clock coordinates.
Do not infer a clock from a timestamp_utc column. Preserve raw index tokens before pandas
or float preprocessing. Explicit UTC calendar strings and uniquely reconstructable finite
binary64 epoch seconds use the approved microtick codec. UTC-aware datetime/Timestamp
coordinates may use a lossless calendar-token path; naive, non-UTC and non-microsecond
values must not be silently coerced or truncated. Boolean clocks are invalid.

History coordinates must be strictly increasing exact microticks. Reject duplicates and
decreasing coordinates. Typed binary64 coordinates require exact-rational microtick
reconstruction, correctly rounded decoding and adjacent-tick uniqueness; do not use
rounded float multiplication. Exact ISO clocks retain their broader admitted calendar
domain. Do not narrow the exact kernel to a plotting or pandas nanosecond range.

Role names and canonical units are in metadata. Every sourceRoleColumns entry is an
identity map: canonical role name to the same column name. All required roles must be
mapped and present, even when their cells are null. Apply required-wins dedup to registry
overlap. An optional omitted mapping binds null even if an unmapped extra frame column
has that role's spelling. An explicitly mapped optional column must exist. Unmapped
extra columns do not become operands. No point-name alias or percent guessing is allowed.

Typed finite integer/real binary64 role cells are observations. Boolean, string, complex,
nonfinite or otherwise nonnumeric typed cells become missing, never valid numbers by
coercion. A CSV adapter separately admits full-match ASCII decimal/exponent text after
trimming and maps nonnumeric/nonfinite tokens to missing. Direct typed string cells do
not borrow that CSV conversion. Do not add physical range clamps or an all-input validity
gate: the original CASE expressions determine what missing operands do.

The binding selects one meaningful string equipmentId. If a history equipment_id column
or Rust equipment_ids metadata is provided, each string must match it exactly. Preserve
labels such as 01 versus 1; do not stringify numeric identities, trim labels into equality,
infer equipment or silently mix scopes. The identity metadata is not a numeric role.

## Binding object

The allowed top-level fields are equipmentId, sourceRoleColumns,
resolvedProofProvenance, plus the condition-specific fields below. Unknown fields refuse.
resolvedProofProvenance is required and has exactly role=operating_status and a meaningful
basis string. It states the caller's explicit resolution or deliberate unbound status;
evaluation must not infer an equipment hierarchy, fan proxy or point association.

ECON-3 and ECON-6 additionally require weatherAssociation even when weather is None.
It contains exactly meaningful siteId, historyEquipmentId equal to equipmentId, and a
meaningful source string. It qualifies the entire caller-owned sidecar/context. Do not
query a tenant-wide source or fetch data. Other conditions forbid weatherAssociation
and any non-None weather argument, including an empty sidecar object.

ECON-5 additionally requires preheatCoilBinding; see PREHEAT-QUALIFICATION.md. That
property is forbidden for other conditions. Names alone never assert same-coil physics.

## Weather frame

weather=None means an empty sidecar. Otherwise Python uses a separate DataFrame with its
own original clock index; Rust uses the separate weather frame object. The two recognized
columns are weather_service_air_temperature and weather_service_air_dew_point_temperature,
both Celsius. Absent variables bind null. Extra variables are ignored and never supply
BAS temperature or a relative-humidity-to-dewpoint derivation. Numeric cell rules match
history. The caller must already scope the whole sidecar to weatherAssociation.

Validate weather clocks with the same exact coordinate codec, but allow duplicate and
unsorted timestamps. Their ordering and per-variable MAX reduction are source semantics,
not invalid history-clock behavior. Do not silently drop invalid timestamp coordinates.

## Validation order and errors

Check the fixed canonical ID before inspecting other arguments. Production admission
later adds its ordinary availability check at this same earliest boundary. Next validate
params, then binding and qualification, then history, then weather, then execute the
batch. A malformed/cyclic input must not preempt an earlier parameter or binding error.
Semantic binding validation precedes input decoding; mapped-column existence is checked
once the frame shape is available, without letting clock conversion preempt bad binding.

Stable codes are unknown_rule, invalid_parameter, invalid_binding, invalid_input,
invalid_timestamp and source_execution_error. Use JSON pointer paths: /ruleId,
/params[/key], /economizerBinding[/field], /input, /timestamps/index and
/weather[/timestamps/index] as applicable. Missing mapped columns and identity mismatch
are invalid_binding; malformed frame/column shapes are invalid_input. Escape dynamic
tokens with ~0 and ~1. Messages may be language-specific. Translate primitive conversion
errors at their parameter/input boundary rather than leaking unrelated codec error codes.

An eligible arithmetic overflow refuses the whole batch as source_execution_error with
SQLSTATE22003. Do not return partial arrays, skip the bad row, clamp, or substitute a
healthy/unknown result. Earlier source CASE gates must retain their lazy branch behavior.

The successful return has exactly the five fields in OUTPUT.md. This is an exact batch
kernel, with no timeline or streaming output. Do not return an empty timeline for valid
nonempty clocks. Future plotting adapters may have a separately reviewed narrower domain;
they must not narrow the exact private function or fabricate history completion.
