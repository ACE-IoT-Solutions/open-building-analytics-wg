# Saved/source-only pause ownership investigation

No additional browser/native/timing run, hook or worker change occurred in this investigation.
Both failed smoke epochs remain original. The second smoke's independent full snapshot and
all DOM assertions passed, but original worker-body CPU start coverage remains HOLD.

## Installed framework witness

The actually installed playwright-core1.66.0 implementation is bundled in lib/coreBundle.js.
At40086 its normal page client enables Target.setAutoAttach with waitForDebuggerOnStart:true.
Its `_onAttachedToTarget` dispatches worker targets to `_initializeWorker` (40313–40316),
which creates its normal child session, enables Runtime, and unconditionally sends
`void session._sendMayFail("Runtime.runIfWaitingForDebugger")` at40337. It also enables child
autoattachment at40338. No public inspector-readiness hook gates that release in this path.
At41326–41339, BrowserContext.newCDPSession(page) attaches ANOTHER session via a root session.
Our inspector uses that second session. Its waiting=true observation therefore cannot establish
exclusive worker-start control while the ordinary Playwright worker client can independently
resume the target. Source/custody hashes and exact source slices are retained in _generated.
These are installed-code witnesses, not a changed Playwright dependency or a new runtime probe.

## Saved second smoke

`/tmp/oba-szdiag-inspector-smoke-scriptrealm1-20261217/capture.json` records profiler-start ACK
and breakpoint arm, but no qualified worker-script pause. The only later instrumentation pause
has URL empty and script hash
940551cdbf6aa4b72e0bd1e41e855a1c63f0d5a07060a82c710097fd24b8d60e.
This equals SHA256 of the exact observer expression `globalThis.__obaSzvavDiagnostic`.
Thus this observed pause was the later inspector metadata read, not the original worker module.
First-prelude token remains null; the existing HOLD is correct. Main.json is now retained but
its presence does not repair the missing CPU-start proof. No body-cold/process-cold credit.

The captured realm records also expose an observer-finalization issue: realm.finish first
recorded no qualified pause, then the metadata read itself triggered the still-armed breakpoint,
adding a later pause/removal/resume. The final realm errors/records differ from the earlier
summary pushed to capture.errors. Both observations remain saved; do not normalize them into
one successful story. Any future realm-finalization source must disarm an unhit breakpoint
BEFORE Runtime metadata reads and terminally prohibit a later token acknowledgement. This
removes misleading observer activity, not a missing cold-start proof.

## Bounded options for review

1. Recommended if the immediate question is evaluate-owned/snapshot/parse/RPC wall cost:
   explicitly mark original-body/process-cold CPU UNQUALIFIED, remove the unsuccessful startup
   breakpoint path from that distinct capture mode, retain prelude-recorded COMPLETE wall spans
   and independently validated full RPC/main-prefix/required-stage coverage. Retain CPU profiles
   only for their actual post-Profiler.start sampling interval; do not imply cold or every-span
   CPU coverage or exclusive-native attribution. Original cold samples and all630 outcomes stay
   present. A parent-reviewed driver contract must separate output/prefix qualification from CPU
   coverage rather than silently suppressing a failed assertion. No budget/endpoint changes.
2. If original-body cold CPU is essential: a distinct tool-only exclusive-CDP browser harness
   must own worker releases, e.g. a controlled raw-CDP transport that withholds ONLY the framework
   worker-session runIfWaiting release until the inspector is armed, or a raw-CDP-owned browser
   without a competing Playwright worker client. This is a larger source/functional review and
   must preserve exact UI action/functions, responses and scientific worker source. Standard
   newCDPSession plus more late hooks does not establish that ownership. No such alternative is
   implemented or tested here.

Neither option adds scientific-worker startup await, message buffering, generated kernels,
answer reuse, threshold changes or an inferred mean-bank optimization. Existing shipping
functional253/36/fullwindows/error/UI proof remains distinct from profiling integrity. Parent
review determines the next explicit scope; no new capture execution is implied by this report.
