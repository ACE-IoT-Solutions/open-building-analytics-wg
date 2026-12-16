# First hosted Linux UI-body experiment

This draft tests the previously frozen a380 UI source on the hosted Linux/x86
runner. It formats each adopted native page once and uses two Vue-owned body
caches keyed by current page identity and exact rendered cell text. Row markers
remain outside the memoized cells; pending, clear, refusal and unmount behavior
preserve the original lifecycle. Native science, worker, WASM and benchmark
source are unchanged from 0066.

The local Mac diagnostic retained all 80 samples: baseline mean 6.495 ms and
p95 7.8 ms; candidate mean 6.590 ms and p95 7.2 ms. The 1.46% mean regression
remains a rejection of a local latency improvement. Lower allocation and the
sparse tail difference justify one first target-platform experiment, without
predicting its outcome or claiming a Linux cause.

Independent review checks source identity, actual Vue renderer/cache disposal,
current and empty page identity, all 70 literal native outputs including signed
zero, and the saved functional, 270-view, full 2k/100k, geometry and export proofs.
It distinguishes independently recomputed evidence from author executions.
The archive retains all local samples, setup failures and custody.

The original hosted RESET failure and PR53 remain preserved. This new draft
changes source and retains the same runners, cases, cold samples, fields,
endpoints, thresholds and failure rules. Its first hosted outcome must be kept.
A passing target run establishes viability for that source, not a comparative
latency improvement. Failure leaves this experiment on hold.
