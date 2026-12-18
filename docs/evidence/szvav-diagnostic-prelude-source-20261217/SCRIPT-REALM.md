# Source-only actual-script-realm handshake amendment

First actual smoke remains FIRST/failed at its new DOM expected-display order assertion. The
full independent snapshot comparison passed. Saved-only checker confirms worker-local prefix/
required stages/final cleanup and full snapshot fields, but no main.json existed and its main
bounds/constructor binding remain UNQUALIFIED. Most importantly, profilerTokenAtPrelude was
null: coldCPU status correctly HOLD despite waiting=true and Profiler.start acknowledgement.
Nothing in this amendment repairs or credits that historical capture.

`validate-saved-smoke.ts` reads only capture.json, actual-replies.v8 and existing253 expectations.
It makes no CDP/native calls and invents no missing main records. Its distinct first receipt is
preserved verbatim. The expected display formatter now sorts keys to match the actual native
wire's Map ordering before comparison; production Table.vue still uses Object.entries and is
unchanged. Two metadata formatter controls verify ordering, nested scalar types and negativezero.
Future smoke saves main metadata (or explicit read failure) in finally even after DOM assertions.

## Stronger proposed start proof

The installed Playwright CDP declarations explicitly expose:
Debugger.setInstrumentationBreakpoint(beforeScriptExecution), scriptParsed.scriptId/url/
executionContextId/hash, paused.callFrames/reason, evaluateOnCallFrame(returnByValue),
removeBreakpoint and resume. Installed declaration/package pins are retained alongside this
source; no live debugger call established their behavior here.

The proposed ScriptRealmHandshake registers metadata listeners before Debugger.enable. After
Profiler.start acknowledgement, it arms beforeScriptExecution BEFORE runIfWaitingForDebugger.
On the FIRST instrumentation pause it requires a top call frame with scriptParsed metadata whose
URL exactly equals the actual attached target's instrumented worker asset URL. That URL must
have exactly one valid constructor diagnosticUUID. Unknown/bootstrap/early/missing-frame paths
are HOLD, never assumed safe. Metadata is bounded64scripts/records,16errors and8pause jobs;
exceeding the pause bound deliberately leaves the target paused/HOLD rather than silently losing
coverage. No arbitrary bootstrap execution is credited.

Only in that actual call frame, Debugger.evaluateOnCallFrame defines an immutable fresh token
and returns its descriptor's value. Existing token, exception or unequal readback is HOLD.
The retained acknowledgement includes exact scriptId/url/sourcehash/executioncontext/callframe,
reason/location and token. Breakpoint removal acknowledgement follows token readback, then
Debugger.resume request/ack. All ordering and failures are retained. Missing first pause or any
extra/unrecognized pause cannot gain coverage retrospectively. Failure cleanup removes its
breakpoint and attempts resume while keeping capture unqualified.

The first prelude still snapshots the token before recorder/native init; actual full coverage
requires BOTH this successful realm handshake and the same token at prelude entry, plus final
cleanup-before-Profiler.stop proof. No default Runtime.evaluate token injection remains. There
is no late onmessage wrapper or native/WASM hook. Process/bootstrap/import parsing cold CPU is
still unclaimed; inspector pause/evaluation/polling overhead remains observer noise, never removed
from timing or represented as exclusively native CPU.

Source checks:62synthetic metadata tests PASS, strict TypeScript and ESLint PASS. These include
actual helper ordering, unknown script/frame/reason, missing pause, token mismatch, evaluation
exception, breakpoint removal refusal, missing profiler acknowledgement and extra pause HOLD.
No new actual smoke, browser, WASM/native evaluation, build or630timing call occurred here.
Parent review precedes a distinct new smoke epoch with the unchanged original healthy input.
