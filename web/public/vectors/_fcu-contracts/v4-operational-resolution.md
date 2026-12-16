# FCU permitted-control-cut operational resolution v4

This is an explicit OBA operational resolution of an ambiguity in the original C7
contract, proposed for independent policy review before candidate freeze/replay.
It is scientifically consequential: a moving mean or readiness can change at a
permitted control cut, affecting segment assessment and duration. It is not merely
a vocabulary refinement and is not a published ASHRAE sampling requirement. Existing
v1/v2/v3 packets, controls and all historical scientific expected bytes stay exact.

## What is held and what is evaluated

At an actual permitted cut, hold the ORIGINAL normalized source evidence and its
validity: current measurement/command cells, current derived diagnostic state,
proof, operator suppression, mode-change claim and configured test parameters.
Holding test parameters does not hold the Boolean test-active state: evaluate
bounded test membership and effective mode/alarm delay at the actual cut time.
Never re-normalize a formerly future/invalid mode claim against the later clock.
No missing current measurement or invalid command becomes known at a cut.

Reevaluate every trailing bank integral and its actual full-window readiness at
cut time over the SAME held observation history. The preceding original sample
holds forward only within its already eligible original interval. Partial positive
overlap from that held value is not a new sensor observation. Bank keys/windows,
original/current availability requirements, arithmetic order and gap/proof resets
are unchanged. Test membership never forces readiness or repairs history; actual
elapsed held coverage alone may satisfy an independent window at a real cut.

Query the known-running transition history over (cut-3600,cut] and its actual
full-hour readiness, without appending a transition or baseline at the control
cut. Current diagnostic state remains the original held state. Under the supplied
60-second grid and fixed3600-second horizon, original change expiry and known-hour
readiness boundaries fall on original grid observations; a strictly interior cut
does not create a new boundary or change by itself. This observation is not
permission to use a row-count approximation for the moving-hour query.

Using these event-time processed operands/readiness, evaluate predicate, mode/test
controls, real confirmation and public reporting. Preserve a genuinely continuous
true streak; do not restore a streak broken by actual unknown/false evidence.
Original-row output arrays still contain original observations only. Segment
boundaries/offsets and v3 diagnostics project the actual cut evaluation.

## No extra event schedule

The allowed cuts remain only known test start/end and known mode-delay expiry
strictly inside an eligible original60-second interval. Deduplicate coincident
cuts and share original observations at endpoints. No cuts cross gaps. Do not
insert window-completion, transition-expiry, full-hour-readiness, ordinary startup
or ordinary confirmation-deadline events. Reevaluate those stages only when an
original observation or an already permitted control cut is actually evaluated.
Do not sort/interpolate new sensor samples or claim a new per-point sampler.

## Exact authority and disclosed ambiguity

The original C7 operational contract, Timers and transition counting, says held
control events are not new sensor observations or diagnostic transitions and test
does not complete means/history. Its States and independent measurement banks
section defines held-time windows. Neither sentence explicitly chose freezing
processed means versus reevaluating their moving horizon at a permitted cut.
The precision addendum resolves independent window configuration, not that point.

The canonical precedent is spec/semantics.md, Control-timer events between
observations: it copies normalized role values, then says "Evaluate all stages on
this expanded timeline and integrate summaries over it." The operating-state
contract additionally prohibits rehabilitating invalid original evidence. C7's
source-intake Shared timing and compatibility proposal permitted canonical reuse
only as explicit OBA operational resolutions; this amendment supplies that explicit
resolution rather than silently importing every canonical-family behavior.
Exact file hashes/sections are in the v4 source-only manifest. Canonical worked
examples and old/new detector answers are excluded from the author packet.

A separate hidden hand-arithmetic event-witness packet freezes simple stage-level
facts before candidate outputs, without invoking any detector implementation.
Native authors never receive those answers. Independent policy/hand review must
precede author handoff or candidate freeze. Any later conflict with an old witness
is a retained first replay failure requiring explicit source/policy review and,
if warranted, a separately recorded erratum. Never rewrite earlier authority to
make a candidate pass.
