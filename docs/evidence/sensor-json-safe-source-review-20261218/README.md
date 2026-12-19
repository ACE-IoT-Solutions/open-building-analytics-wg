# Source-owned sensor parameter fingerprint preprocessing

The [corrected proposal](_generated/source-proposal/JSON-SAFE-SUCCESSOR.md) follows
the pinned original runner: `json_safe(params)` converts dictionary keys before
sorted JSON encoding. Distinct keys can therefore collide as strings; replacement
retains the first string-key position. Builtin key spelling, nested scalar/list/dict
recursion and nonfinite-value handling now have an explicit native owner.

An earlier uncompiled draft incorrectly assumed raw mixed keys reached JSON sorting.
That draft and its original controls are preserved as superseded history. Twenty-four
corrected controls were independently frozen before the new source checkpoint
`ee1e50357`. Root checked the four exact changed-owner postimages, their source92
beforeimages, three unchanged constructor/runner/escape owners and three authenticated
original source witnesses. See the [bounded review](_generated/parent-review/receipt.json).
The exact four reviewed source files are archived alongside the proposal.

This checkpoint has only static checks. It does not inherit the earlier source92
native98 execution credit. No new compiler, native evaluator or Source call occurred;
the exact three original escaping outcomes remain unchanged. NaN construction and
identity, huge-integer process formatting, broader clock/provider/nullable domains,
changed-source qualification and public admission remain open. No input cap or new
public refusal is introduced to conceal those gaps.
