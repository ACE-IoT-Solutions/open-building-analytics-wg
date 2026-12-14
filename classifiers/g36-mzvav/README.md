# G36 classifier and gate fixtures

`typed-inputs/` contains separate pre-fix, hand-authored API ingress examples. Numeric-looking
text remains text at this boundary: state text is missing evidence and timestamp text is an
invalid timestamp. CSV fixtures remain in `vectors/`, where adapters explicitly parse numeric
lexemes first. The two sets test different boundaries; these typed examples do not change the
original44 CSV or25 stage fixture identities.

Frozen contract g36-mzvav-state-1. The original39 classifier and18 stage fixtures were authored
and independently reviewed before native implementations. Additional reviewed branches preserve
literal hand arithmetic. The frozen contract is
[operating-state.md](../../spec/operating-state.md). Native utility checks consume this corpus independently; these are not fault-rule matrix cases.
Existing fault-vector input and expected files remain unchanged.

`vectors/<case>/` contains independent binding/classifier examples. Each case has configuration
and hand derivation in `case.json`, original CSV observations in `input.csv`, and literal row
outputs or a structural error in `expected.json`. CSV blanks and explicit NaN/Infinity represent
missing evidence; expected JSON uses ordinary null. Extra input columns do not imply bindings.

`stages/<case>/` separately specifies elapsed-time processing for independent measurement
windows and optional state gating. These are
small, explicitly synthetic stage examples, not catalog cards. Their comparison is the literal
predicate in case metadata, normally processed temperature >0. No existing rule generated these
expected results. Fan proof is the explicit status threshold0.05; timestamps are UTC and the final
sample holds no time. No startup/mode/test suppression is configured in these isolated examples.

The stage cases distinguish known unsupported state, missing state and unknown fan proof; exclude
known unsupported duration from the rule-active denominator; and check conservative summary
precedence. Window cases distinguish a known past average from a null current required sensor,
and show that nonsmoothed missing evidence does not erase valid measurements.

Schemas are under spec/; run `uv run python scripts/validate_classifier_fixtures.py` for structural
validation without executing any native classifier. Native utilities may compare against these
literals; they must never rewrite them as an oracle. Utility results do not verify unimplemented
fault-rule cards. Classifier and independent-window stage corpus sizes are 44 and 25 cases respectively.

The independent-windows-without-state stage case has no allowedStates and no operating_state
column. Independent averaging is selected by windows, without requiring a classifier or state
gate. Gate-specific exclusions apply only when allowedStates is explicitly present.
