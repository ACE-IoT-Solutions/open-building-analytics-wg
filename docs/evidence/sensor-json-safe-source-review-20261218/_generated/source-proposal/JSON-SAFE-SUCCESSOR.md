# Source-owned fingerprint key preprocessing

This is an uncompiled source checkpoint. No Source function, constructor,
native helper, test, public API or scientific fixture was called. Source92 and
its native98 proof remain historical evidence; this changed owner has no new
execution credit.

The initial 18-control proposal assumed raw dictionary items reached JSON
sorting. Static inspection of the actual reached owner disproved that premise:
original `base.py94` first calls `json_safe(params)`; authenticated
`evidence.py107–108` builds `{str(k): json_safe(v, ..., role=str(k)) ...}`.
Only that new string-key dictionary reaches `json.dumps(..., sort_keys=True)`
at base.py95. The preceding draft and all original controls are preserved,
uncompiled and unexecuted. Their mixed-key TypeError expectations are not valid
expectations for this runner. This correction comes from pinned Source, with no
observed-result backfill.

## Joined owner and order

1. Existing `parameter_dict` constructs actual keys, coalesces equal bool/int/
   float keys, and retains the first key identity and insertion position.
2. Existing runner parameter resolution retains default/update/legacy alias and
   cross-rule inheritance order. Confirmation conversion still precedes normal
   fingerprinting at runner.py613–614. The earlier missing-role branch still
   fingerprints at runner.py607–609 without that conversion.
3. `parameters::fingerprint_record` reconstructs the actual resolved ordered
   dictionary, including its foreign keys and final normalized string values.
4. New `fingerprint_safe` owns the reached plain-wire scalar/list/dict subset of
   evidence.json_safe. Only this authenticated mapping phase uses Source scalar
   `str(k)`: `None`, `True`/`False`, decimal integer, ordinary float spelling, and
   string identity. It does not apply JSON's direct bool/null key spellings.
5. Key text is evaluated before recursive value conversion and dictionary
   insertion. Distinct original keys can collide after spelling. Replacement
   changes the value while retaining the first string-key insertion position.
   For example int1 and string1 are distinct constructor keys, then collide;
   boolTrue and int1 instead coalesce before spelling and preserve the original
   bool key, yielding `True`.
6. Scalars preserve kinds; nonfinite float values become null. Lists recurse
   with the existing role. Nested plain-wire objects already have string keys;
   their Source `str(string)` is identity, and values recurse with role=key.
   Scalars/lists/dictionaries do not inspect role. This is not an implementation
   or equivalence claim for Source's separate pandas Series/DataFrame summary
   branches or arbitrary foreign Python mappings/`__str__` methods.
7. The existing owned encoder sorts those resulting string keys by Unicode
   codepoint order, emits default-space/ensure_ascii JSON and computes the
   unchanged source-defined fingerprint. Source `_json.c` raw mixed-key item
   sorting is not reached here. No artificial natural TypeError is added.

The exact original three SourceRefusal mappings and compute catch are unchanged.
Constructor or confirmation exceptions retain their earlier phase. Internal
invariants stay private; no fourth SourceRefusal, caller cap, fallback or omitted
key is introduced.

## Independent controls and preservation

Controls were frozen in f8a30e574 before corrected source authoring:
`_generated/json-safe-controls.json`, SHA
`d4a93632f14d431dbbed0be7e79a83a8cfb1a6340abb39d0bcae957a67d4bf7f`.
They preserve all 18 prior input definitions, provide corrected literal Source
preprocessing outcomes, and add six collision/nested-scalar controls. Ordered
safe entries are separate from sorted JSON, so a future observer can detect
incorrect collision position as well as final encoded bytes. The four long-key
controls now test string conversion before lexical sorting, independently of
CPython minrun/merge implementation. The confirmation-None priority is unchanged.

`_generated/json-safe-source-finding.json` authenticates base/evidence/runner
against the already executed original source loaded-module ledger; their exact
raw source bytes and six wrong-draft files are retained compressed. No old
control or scientific request/expected byte was overwritten. The archive92/
native98 and earlier SPIKE epochs remain their exact separate source scopes.

## Unresolved broader input/runtime ownership

Original `json.loads` may accept nonstandard NaN/Infinity, while current owned
strict JSON rejects those constants. That rejection does not prove original
Source cannot receive them. Original NaN key identity/coalescence remains a
separate unfinished owner; emitting `nan` for an already owned scalar key is not
a claim that broader construction/identity is complete. Infinity from ordinary
finite-grammar float overflow remains distinct from nonstandard tokens.

The current owned integer renderer has no implicit decimal digit cap. Source
`str(integer key)` and later JSON integer formatting depend on its process digit
policy. The qualified process observed 4300, but huge-integer policy is still an
explicit unresolved runtime owner, separate from arbitrary JSON integer input
ownership. No wire cap, global setter, implicit disabled policy or universal
wide-integer Source parity is introduced or qualified here.

General Timestamp strings, provider/dateutil/local/extreme ABI and nullable
scientific owners remain separate. This checkpoint changes no cards, metadata
admission, source fixtures, public capability or existing proof claims.
