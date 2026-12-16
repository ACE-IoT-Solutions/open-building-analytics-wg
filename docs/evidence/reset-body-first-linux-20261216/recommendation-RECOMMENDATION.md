# One first target-platform run is justified as an experiment

Recommendation: yes, conditionally authorize ONE first hosted Linux/x86 CI run of
the isolated, unchanged two-body a380 product candidate. This is a target-platform
hypothesis test, not latency promotion, PR acceptance or reversal of the preserved
Mac result. No change/push/run is performed by this recommendation.

Why this candidate clears that limited bar:

- The actual-source memo/cache-owner, all-field, paging/shrink/empty/unmount,
  geometry/fonts, exact-export, source70/raw270/full2k and100k functional evidence
  is substantial. The proposed hosted run tests performance uncertainty rather
  than knowingly carrying a functional defect.
- Local all40/arm means6.495->6.590ms (+1.46%) fail the local material-gain gate,
  but do not establish a universal architecture/runtime regression. P95 improves
 7.8->7.2ms while max/colds remain10/10 versus baseline10/9.6. Together with lower
  allocation and only two memo owners, this provides a plausible, unproven
  target-runtime sensitivity hypothesis. No specific GC/Linux cause is asserted.
- The row-instance f8a is weaker evidence for a target run: its mean+5.65%, p95
 7.5->7.8 and worse first updates accompanied allocation savings. It demonstrates
  that allocation alone is not latency proof. a380 removes that per-row ownership
  overhead, so f8a's result does not automatically settle a380 on another platform.

Risks remain material. Both candidates retain the inherited style work; dominant
style cost may swamp allocation savings on Linux too. Forty local samples give a
sparse tail estimate (P95 is the third-largest observation), not confidence-tested
proof of improved tails. Hardware/JIT/browser/load differences can help or hurt.
A hosted pass could be incidental and a failure would be unsurprising. Instrumented
local ABBA absolute times must not be presented as directly comparable to a different
hosted acceptance harness. Preserve the Mac rejection exactly as contrary evidence.

Bound the authorization before any push/run:

1. Freeze the exact tested product diff/source, dependency/toolchain locks and
   actual built/served main, worker and WASM identity. Do not fold in NBSP/barrier/
   measurement-order or unrelated native changes. If integration requires another
   source commit, state that identity explicitly rather than calling it exacta380.
2. Use the original accepted first-campaign driver, cases, samples, cold starts,
   full2000-row histories, every displayed field/summary, exports, endpoints,
   budgets and failure behavior. No narrowed table, warm subset, threshold change,
   retry-to-green, benchmark staging or extra measurement instrumentation.
3. Record target OS/architecture/CPU, browser/runtime, build/assets and execution
   context. Retain all first outputs/failures and samples, even setup failures.
4. Precommit outcomes: any correctness/custody/budget failure is HOLD with no
   automatic unchanged repeat. A complete pass establishes target viability only;
   it does not itself prove material causal improvement or erase Mac regression.
   If no equivalent target baseline exists, do not claim comparative gain.
5. Root reviews that first outcome before any merge, promotion, strict rerun or
   further CI/PR retry. One authorized changed-source target run is the entire scope.

This deliberately permits one platform experiment despite the local material-gain
failure. It does not silently redefine that gate as passed. Continuing to alter
source or repeat unchanged runs until one passes would not be justified.
