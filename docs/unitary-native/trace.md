# Native FCU diagnostic projection

The response envelope separates the existing five-field result contract (policyId,
three truth arrays, summary) from diagnostics. This does not broaden historical
expected schemas or manufacture old authority for new fields. Independent hand
trace controls must qualify new diagnostics before any native acceptance claim.

Every original-row trace array has exactly timestampsUtc length. timestampUtc copies
original admitted strings. state contains derived FCU state1..4 or null, with null
reason only when known; unknown reasons distinguish invalid/missing installed command.
processedMeans has exactly the selected condition's S/R bank keys, each containing
value:number|null, ready:Boolean, reason:string|null. A nonready bank has null value
and a distinct current_missing, measurement_warmup, proof_off, unknown_proof or gap
reason as applicable; these diagnostics do not replace raw/summary reason precedence.
transitionCount is null for noncounter rules or a counter lacking full-hour readiness.
rawReason records actual hidden predicate/warmup/context failure even when suppressed.
operatorSuppression is false/true/null for known0/known1/unknown reportability.
heldSeconds is60 for eligible forward grid intervals,0 for gaps and final observations.

segments is the ordered full positive-duration held/event partition. Each segment
retains sourceRow, startOffsetSeconds/endOffsetSeconds, triggering event label,
derived state, raw,
unsuppressedConfirmed, public confirmed, actual operatorSuppression and unresolved
reason, with its active/covered/fault duration contributions. There are no segments
for excluded gaps or the final zero-duration row. Original rows still have their
instantaneous truth outputs even if a later control event changes a held contribution.
A segment begins at an observation, test_start, test_end or mode_expiry. Coincident
starts use event priority observation, test_end, test_start, mode_expiry; evaluate
all applicable controls at that same instant once. Event labels describe the instant,
not separate fictitious samples. Boundaries use native binary64 second offsets within the eligible original60s
interval, relative to the exact admitted original-row timestamp. This preserves
submicrosecond control boundaries without rounding them to UTC microseconds or
introducing a new parameter quantization rule. Original-row strings are never
reformatted. Offsets obey0<=start<end<=60 and cannot cross source intervals. Output objects contain only schema-declared fields.

Each schema null has explicit companion reason where applicable; no nonfinite JSON
is emitted. Preserve binary64 signed zero in value representations. Never round
source durations or temperatures for export. Summed segment contributions reconcile
exactly with the result summary under the reviewed duration arithmetic. No diagnosis
claims, commissioned-control settings or inferred physical topology are added.

Field authority: classification/means/reset/readiness are `fcu-science.md` sections
Classification and Independent banks; raw/suppression/confirmation are Mode/test
and Alarm suppression; held segments inherit Binding and clock/Timers sections of
the original operational contract. Event projection priority/formatting and envelope
field names are new explicit transport choices, not claims that source tables named
an ABI. No schema permits a browser-side replacement evaluator.
