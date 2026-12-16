# Frozen private-candidate diagnostic priority (draft v1)

This contract precedes candidate output comparisons. It is private, not a public
transport/error schema and not actual card/capability admission. Test-only draft
admission descriptors cannot admit OA-1 globally. Every refusal is a ValueError
subclass carrying code, JSON-pointer path, message and optional sqlstate.

1. Exact private admission descriptor/profile/rule and explicit caller rule
   selector are validated before touching payload. Default unavailable refuses
   `candidate_unavailable` at empty path. Wrong selector refuses `rule_identity`.
2. Payload must be str or UTF-8 bytes. Reject malformed UTF-8 or literal lone
   UTF-16 surrogates, invalid JSON/nonstandard constants, duplicate decoded keys
   at any depth and escaped lone surrogates as `strict_json` at empty path.
   Non-string/non-bytes payload refuses `request_shape`. No custom mapping/getter
   is used as a payload. Strict decoder does not silently fix or reencode input.
3. Closed root object, exact profileId/ruleId and explicit binding/physical role
   structure are validated before scientific arrays. Unknown/missing structural
   members refuse `request_shape`; identity mismatch refuses `rule_identity`.
   Binding/physical shape/unit mismatch refuses `binding` with member path.
4. Clock field then each clock in input order: type/ISO/calendar/precision/offset
   and UTC-domain errors refuse `clock`; normalized duplicates/descending clocks
   refuse `clock_order` at first offending index. No sort or clock inference.
5. Closed columns, required/bound presence and unbound absence, then lengths in
   fixed role order, then numeric cells in role order and row order. Refuse
   `columns`, `column_length`, `numeric_cell` respectively. Finite binary64/null
   only, no Boolean/string/nonfinite coercion. These canonical refusals are
   explicitly different from original SQL input/coercion behavior.
6. Parameter adapter selector/closed shape then poll finite >=1 validation.
   Canonical values are checked in documented canonical field order and defaults
   inserted. Unknown/bad-kind/range controls refuse `parameters`. Source-tuner
   adapter preserves original retired-before-ordered-overrides priority and exact
   original ValueError message as `source_parameters` at /parameterization/overrides.
   The alias pop/setdefault mutation happens on a copy preserving decoded order.
   It does not mutate input or validate a discarded legacy value. Poll Boolean
   rejection is the expressly narrower canonical admission.
7. Source arithmetic executes only after all admission. float8 overflow,
   underflow or division refusal becomes `source_execution_error`, empty path,
   sqlstate22003 (or22012 for a true zero divide if reachable). Native helper
   message may differ from PostgreSQL's message; sqlstate/class attribution is
   explicit. No unknown/healthy result replaces refusal. Row/path attribution is
   not claimed: PostgreSQL optimizer evaluation order is not an oracle for it.

Availability and root identity beat malformed clocks; clocks/column problems
beat parameter failures; source-compatible parameter priority applies within its
adapter after canonical admission. These priorities deliberately differ from an
arbitrary upstream CSV/SQL loader and are not represented as original diagnostics.
Exact lexical JSON-syntax positions and source statement error positions are out
of scope. Refusals never return a partial aggregate.
