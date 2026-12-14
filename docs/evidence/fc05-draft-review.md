# Isolated FC05 authoring receipt

Prepared2026-12-14 UTC in `/tmp/oba-fc05-draft-20261214`, detached from0863064. Current shared
schemas, roles, source pins and validation scripts were copied only into this isolated tree.
No files were copied back to the shared branch. No FC05 native code or conformance exists.

The card is revision1/spec0.2.0/status draft, with an explicit independent agent reviewer and all six implementations
explicitly absent. It has65 original hand vectors, notes, original equipment highlight/text data,
a generated logic-presentation graph and worked-example timing data. All seven minimum kinds
are present. This is authoring and structural validation, not native verification or human approval.

## Roles, source and fan placement

`discharge_air_temperature` is the exact own-equipment role from pinned Open-FDD, and its FC5
registry already requires that role. It is not a terminal sensor or propagated AHU temperature.
The isolated role registry adds it with unchanged upstream s223 grounding/value type, pinned
Haystack markers and a Brick1.5.0 discharge-temperature term witness. Full Brick source bytes
matched the existing source hash; only rdf:type/rdfs:label triples were added to the local slice.

Public Addendum u supplies the FC5 equation, state1 applicability, MAT omission, means/defaults
and timing context. The cached full PDF matched its existing pin. Its sensor-placement note
assumes SAT downstream of the supply fan. FC5 has a POSITIVE fan-rise term on the RHS. This
draft requires actual placement provenance and allows0 only for an explicitly outside-pair fan;
it does not infer a negative correction. Addendum p independently corroborates the inclusive
comparison and placement note in the web PDF reader. Direct byte re-download of that corroborator
returned403, so this receipt makes no new byte-hash claim for p.

No automatic omission for an absent heating component is asserted beyond the source's MAT
instruction. The supplied state1 binding must represent installation facts. A missing valve point
is not evidence of absent hardware. The card requires no new direct valve or damper inputs.

Pinned Open-FDD notebook, cookbook, SQL and registry source hashes/lines are in
[the JSON receipt](fc05-draft-review.json). They use inclusive algebra but current measurements,
a heating-command threshold,600s confirmation and different error/fan defaults. They were not
executed to generate expectations. Pinned LBNL MovingAverage/TrueDelay is operator context only.

## Hand vectors and teaching scope

Literal cases include equality/just-below/just-above; adjusted sensor allowances and explicit
outside-pair fan correction; default300s means plus1800s persistence; dynamic SAT and MAT examples
that distinguish means from current readings; independent holes; current-null/past-mean-known;
unknown/unsupported state transitions; state-excluded active time; activation surviving state and
measurement changes; proof/gap resets; mode suppression; sparse bounded-test events; unbroken
streak restoration; default7200s expiry; and conservative coverage/summary precedence.

Expected arrays and elapsed totals were hand specified before any FC05 predicate. The authoring
script only serializes supplied constants/arrays and formats input timestamps. It imports no
native rule, stage evaluator or expected-output generator. The default-timing repetition counts
are literal hand counts: first five rows unknown, next thirty raw-true/unconfirmed, last six
confirmed, with only the last five60s intervals contributing300fault seconds.

Card/notes cover description, purpose, applicability, inputs, equation/symbols, parameters/ranges,
worked arithmetic, figures, false-positive limits, measurement-first next checks, variants,
provenance, implementation status and downloadable vectors. Shared portal anchors/rendering,
native verification and an attributed LBNL dataset illustration remain outstanding. Original hand data is not described as provider dataset evidence; a later dataset illustration
must retain the actual provider provenance, including simulation where applicable, and no claim covers all15 conditions.

## Checks actually run

- Isolated card/vector validator:4 cards and structural fixtures valid.
- Isolated role validator:11 roles pass pinned term witnesses.
- Isolated authored-rule index regenerated with4 entries and explicit future targets.
- Logic graph is presentation generated from the authored expression, not native code.
- Relative Markdown links and the500-line authored-file gate pass.
- Local source-reference checker accepts21records; this is not a new online rehash claim.
- FC05 native cases run:0; all implementation statuses remain absent.

The JSON receipt records the FC05 artifact digest and exact algorithm. Any later edit invalidates
that receipt until regenerated. Native conformance, shared integration and page acceptance are
separate later gates; structural checks and recorded agent review do not establish them.

## Independent source and arithmetic review

On2026-12-14, Codex agent /root/spec independently checked the public equation, state1,
SI defaults, positive fan placement and exact own-AHU role meaning. The reviewer manually read
all65 inputs, expected arrays and derivations and found no arithmetic, gate or timer defect.
Public Addendum p was added as an explicit corroborating witness for the clear inclusive glyph.
The reviewer correctly distinguished the outside-pair zero correction as an explicit OBA
commissioning resolution and requested provider-accurate dataset wording; both clarifications
are now recorded. Card status remains draft and every native implementation remains absent.
This is agent review only; shared integration, native/browser verification and an attributed
dataset illustration remain separate future gates.
