# Predeclared private admission controls

Declared before first candidate evaluation. These are contract controls, not
original source oracle outputs or newly invented scientific examples.

- Missing/disabled/wrong-profile descriptor precedes a poison payload and bad
  selector: candidate_unavailable, empty path, no payload operation.
- Enabled descriptor plus wrong selector precedes poison payload: rule_identity.
- Duplicate decoded keys at root, nested overrides or escaped aliases refuse
  strict_json. Named NaN/Infinity, invalid UTF8, raw/escaped lone surrogates refuse.
- Root1 + overrides1 +94 nested arrays is depth96 and may pass with the nested
  value discarded by legacy-new precedence. One extra array is depth97 and must
  refuse strict_json before parameter selection. Brackets/quotes inside strings
  do not affect depth. Legacy alias1e400 discarded by valid new0 must pass.
- Ordinary object and the serde private-number marker object as consumed poll
  refuse source_parameters, never become numerical values. Boolean poll refuses.
- Invalid old alias is discarded with valid new0; invalid new remains invalid
  with valid old. Remaining invalid override insertion order determines first path.
- Repeated clock within an equipment refuses timestamp. The same clock in distinct
  source equipment groups is valid. NUL source identity refuses equipment_identity;
  empty, whitespace and nullable source identity remain accepted as source keys.
- A source record missing a role refuses columns; a deliberately excluded relation
  column through the harness-only argument yields observed source42703. A NULL
  role cell remains permitted. Bad numeric-kind/bool/nonfinite cells refuse.
- Bound facade requires declared nonblank hardware, exact source identity and all
  source roles/units. Wrong unit, foreign identity, multiple groups or unsorted
  clocks refuse. Empty history produces aggregateNULL under the explicit binding.
- An ignored huge old alias must not weaken global JSON strictness: a named NaN
  inside that old alias still refuses. Unicode text and signedzero raw requests
  retain their exact input bytes in successful Output.

Scientific assertions only use the67 frozen source observations, including actual
NUMERIC text, source missing-column/overflow SQLSTATE and complete group sets.
No control derives its wanted output from candidate code or a candidate run.

External hardware nonblank uses the shared Unicode White_Space25 interpretation,
not Python's four additional C0 strip characters. Hardware U+001C is nonblank;
U+0085 and U+3000 alone are blank. Source equipment keys remain unchanged.
