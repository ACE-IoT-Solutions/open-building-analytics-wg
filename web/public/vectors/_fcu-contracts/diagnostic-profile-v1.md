# FCU native diagnostic projection profile v1

This additive normative compatibility declaration names
`oba-unitary-fcu-json-diagnostics-v1`. It documents the diagnostic projection already
specified before native candidates by source-only amendments v3/v4. It does not
change those frozen bytes or retroactively make historical comparisons pass.

## Identity and binding

The existing wire transport `oba-unitary-fcu-json-v1` MUST be interpreted with
`oba-unitary-fcu-json-diagnostics-v1`, including the v3 vocabulary and v4 permitted
control-cut resolution at source commit
`5e17b63d50d8533f9323c67d716b5762fa7124ec`.
This is a normative transport-bound profile identity, not a request/response field
or independently selectable payload option. No new wire field is admitted.
Conformance reports MUST state the transport, diagnostic profile, scientific policy
and pinned source revision together. A policyId alone does not establish diagnostic
or whole-result compatibility with an older projection.

The unchanged scientific policyId `oba-g36-fcu-sz-60s-v1` identifies shared predicate,
bank, proof and clock policy. Its retention does not promise identical summary reason
categories or classification displays across transports. The native envelope includes
both an existing result shape and newly specified diagnostics; shape continuity does
not establish unchanged semantics for every existing result field.

## Two explicit projection differences

Legacy `classification.states` is a proof-qualified display: the retained FC2–FC5
cases use null while equipment is off or operation proof is unknown. Native
`trace.state[*].state` is the instantaneous command-derived FCU state, independently
of operation proof, mode/test and suppression. State-history resets and eligibility
remain separate. The v3 State diagnostic section specifies this independence.
These fields MUST NOT be treated as the same semantic quantity. Eight first-replay
strict comparisons failed and remain failures against the historical projection.

Legacy missing-mode cases classify `summary.reason` as `missing_required_input`.
The native v3 Raw and segment diagnostics section assigns missing/future original
served-group mode evidence to `unknown_context`; the native summary uses that
category under its unresolved-interval priority. Five first-replay strict result
comparisons therefore failed. This is an explicit result-reason compatibility break,
not merely a new field name. Both projections block assessment; identical raw values,
status and durations do not eliminate the reason discrepancy.

The original operational contract requires missing mode to block raw even in test
mode, but does not explicitly assign that fact to one of these two reason categories.
Its summary lists both categories. V3 makes that assignment specific. Statements
that summary decision order is unchanged MUST NOT be read as a claim that all category
assignments or full summaries remain compatible. This profile records the versioned
native taxonomy while preserving the older expected authority unchanged.

No global rename of unknown_context to missing_required_input is valid: unknown
state and competing unresolved intervals have distinct provenance and priority.
Any future compatibility adapter MUST explicitly declare its historical projection,
retain provenance and be independently checked; this document defines no adapter.

## Separate control-cut resolution

V4 reevaluates moving banks/readiness at already permitted held control cuts using
original normalized evidence and validity. It is a scientifically consequential OBA
operational resolution of an ambiguity, rather than a diagnostic vocabulary change
or published ASHRAE requirement. This profile incorporates that frozen resolution
without using it to explain away the thirteen v3 taxonomy/projection conflicts.
Its independent hidden-stage and event-time coverage MUST be reported separately.

## Exact compatibility evidence and scope

The [first-conflict ledger](../evidence/unitary-fcu-native-compatibility-20261215/first-conflicts.json)
retains all thirteen original fields/values and native first values, exact source
expected hashes, v3/v4/source hashes, qualified-fixture identity and first-replay
hashes. It is reviewer evidence containing first candidate outcomes; it MUST NOT
be supplied to independent native authors or still-blind hand-oracle authors.
The original first replay remains authoritative for the failures; this additive
ledger neither modifies expectations nor relabels a strict mismatch as a pass.

That campaign executed 226 requests per language once, with two predeclared private
API limits skipped. It found thirteen comparison failures per language and zero
checked response-schema, invariant or protocol failures. Compared original raw,
unsuppressedConfirmed and confirmed truth arrays, summary statuses and duration
fields matched. These are bounded source-predicate/result observations, not full
legacy reason/classification compatibility or an independent fulltrace oracle.
Cross-language agreement supplies regression evidence only.

Native full-profile qualification additionally requires independently reviewed
hand-authored complete native envelopes, including the separately commissioned
42-case authority when frozen, reviewed and replayed. Their coverage and outcomes
MUST be reported on their own terms; this declaration asserts no results for them.
Hidden five-stage expected bytes and original operational/SZ witnesses retain their
independent authority. The 155 abstract/SZ witnesses absent from the first replay
projection MUST NOT be counted as passed. Passing schema, duration reconciliation
or other invariants cannot substitute for independent expected diagnostic values.

An admission report MUST retain the thirteen strict legacy failures, identify which
fields are compatible, and state unresolved fulltrace/hidden/operational coverage.
It MUST NOT describe the candidates as fully unchanged-legacy conformant. Future
profile changes require a separately versioned declaration and corresponding evidence.

All rules remain educational reference screening logic, not commissioned controls.
No full licensed-Guideline approval follows from this profile or replay.
