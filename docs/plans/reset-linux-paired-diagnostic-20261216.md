# RESET Linux paired diagnostic, prepared for review

This branch adds a separate diagnostic harness and workflow with one narrowly restricted push trigger. It changes no product,
scientific kernel, worker, original performance test, threshold or expected value. This fixed version has not
been pushed or executed. The earlier b221 version ran once and failed during metadata setup,
before any measured actions; its immutable first failure is described below. Preparation
builds have not run locally.
Root must review the concrete source and separately authorize execution.

The first PR54 hosted run failed the original strict16.7ms UI budget: all20 samples retained,
mean17.28ms, upper median17.40ms, p9521.00ms, first/maximum24.70ms. The two separate warm-worker
cohorts passed5ms. Other244 browser tests passed. Original PR53/54 first failures stay preserved;
this harness neither retries those jobs nor permits promotion. PR54 used AMD EPYC9V45 whereas
the earlier19.6ms result used Xeon hardware:21 versus19.6 is not a controlled source comparison.
A new GitHub runner may have another CPU; record its actual hardware and compare arms there.

[Preparation](../../web/diagnostics/reset-linux/prepare.sh) checks out immutable original
`0066c1597d300051ed398dc0b129f560a5696813` and two-body memo candidate
`a380df004f1420ec1c0fdc36530cd45bbc2f9814`. It requires unchanged scientific/worker/lock source,
builds one WASM package and copies those exact bytes to the other arm, then builds both portal
sources without changing their tracked files. It retains build logs, both actual distributions
and per-file Git-tree identities. Build/setup failures stop without a campaign retry.

The [driver](../../web/diagnostics/reset-linux/run.mjs) verifies the exact five-file candidate
diff, commits/trees/locks, shipping index→main→observed worker→WASM bytes against disk and each
other where unchanged, before and after each block. It launches four fresh browsers in ABBA
order,20 original actions per block,40 per arm. All cold samples remain. No uninstrumented
acceptance campaign or threshold assertion is included. Output must not already exist.

[External browser hooks](../../web/diagnostics/reset-linux/browser.mjs) forward Worker
construction/messages and add timestamp/mark records for input, postMessage entry/return,
worker reply and complete DOM. The input requestAnimationFrame, alternating confirm_min0/60,
2000-row original cohort, native evaluation and original MutationObserver timestamp remain.
That callback captures ended immediately on entry and accepts it only after a fresh token and
all200 consecutive rows×9 exact cells match. The added domVerified trace mark comes after that
check; its timestamp must never replace the stored callback-entry endpoint. Exact summary
checks occur outside the endpoint. Store mark.startTime and numeric stage timestamps for trace
clock alignment; do not assume arbitrary worker/profile clocks share a time origin.

Before measurement, a separate actual worker produces both complete2000-row native exports;
they must agree byte-for-byte across arms. This is regression evidence from the unchanged
kernel, not a new scientific authority. All20 measured request bodies must match the original
cohort and native evaluation count. Final UI download must exactly match the complete final
native export. No extra native evaluations occur during the measured actions. No cell, style,
canvas or heap hooks are installed. Summary/export verification adds diagnostic workload
outside the original endpoint and is disclosed rather than called acceptance parity.

Each block records actual browser executable/hash/command line/protocol, CDP timeline/V8/User
Timing trace, main-thread sampled CPU profile at1000µs, metrics and stage records. Trace and
profile collection perturb execution; instrumented durations cannot establish acceptance.
The final extra requestAnimationFrame captures post-endpoint style/layout/paint without moving
an endpoint. Failures retain partial browser stages/requests/measurements, errors and available
trace/profile output. No retry loop or successful-only sample filtering exists.

[Custody/context helpers](../../web/diagnostics/reset-linux/custody.mjs) record source and HTTP
hashes plus runner/image environment, CPU/cgroup limits, processes, load, memory and disk.
Use the trace to inspect input→post, post→reply, reply→complete and after-complete→next-input
separately. Identify renderer-main/worker threads; report nested/overlapping durations honestly.
CPU stacks can identify functions but sampled weights are not exact wall time or causal proof.
Retain all80 raw actions, cold/all statistics, traces/profiles, exact full exports and failures
before proposing a narrower source hypothesis. Ambiguous attribution means HOLD.

The [dedicated workflow](../../.github/workflows/reset-linux-diagnostic.yml) triggers only on a
push to exact branch `experiment/reset-linux-paired-diagnostic-fix-20261216` that changes this
workflow path. The job also requires that exact ref and first run attempt; rerun attempts are
skipped. Root will review concrete files before explicitly authorizing the first push as the
one-run diagnostic authorization. No fixed-version push or PR has occurred. Existing CI is unchanged: its
push filter is main only, Modelica also main only, deployment deploy only, and release tags
only. No duplicate acceptance job is triggered by this diagnostic branch push; no PR is opened.

Optional workflow_dispatch retains an explicit approval string and exact-branch/first-attempt
guards. [GitHub requires the workflow on the default branch](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)
for dispatch, so this optional route is not relied on and does not authorize registration or
merging. This temporary diagnostic tooling is not product promotion. Applying another workflow
change/push could create a new run, so no later push or manual run is authorized by preparing
this file; retain the first result/failure without retry.

Prepared-source validation: Node syntax checks on all three modules, bash syntax, Prettier and
scoped ESLint pass. Initial lint ran from the wrong config directory, then found one unused
object destructure; both were corrected before the final pass. No browser, native evaluation,
Vite/WASM build, hosted workflow, performance or scientific conformance run has executed for
this fixed version. Existing functional/scientific proofs remain inherited through unchanged
source; the harness itself still needs review and a separately authorized first execution.

Protocol references: [CDP Tracing](https://chromedevtools.github.io/devtools-protocol/tot/Tracing/)
and [CDP Profiler](https://chromedevtools.github.io/devtools-protocol/tot/Profiler/). Keep the
installed protocol/category inventory and fail on unsupported required commands rather than
silently changing instrumentation. This portal remains educational reference screening logic,
not commissioned controls.

The original first diagnostic source b221399292575f3f6cac941d5a9305d59148af9e remains untouched
on its original branch. Run49824416962/job153515359954 stopped at required
Browser.getBrowserCommandLine: Chromium reported that --enable-automation was not set. There
were zero measured actions, no started CPU/trace session and no ABBA result. Three initial
setup evaluations and two complete2000-row reference exports are retained. Artifact17013680173
SHA256 `7f0593446d1df035de6be7f8d71cc1062086d96e87ca801e59e25ce946ea2a38`,
16,372,191 bytes, plus the complete decoded job log are preserved under
`/tmp/oba-reset-linux-hosted-first-20261216`; all24 ZIP members were hash-pinned and21,800 nested distribution
regular members were streamed without extraction. Actual failed runner was AMD
EPYC7763, another reason to avoid cross-run hardware comparisons.

The fixed metadata path requires browser-target SystemInfo.getProcessInfo, preserves the full
reported process list immediately, selects exactly one safe browser PID, and reads its live
Linux /proc PID exe/cmdline. It stream-hashes the actual executable, retains exact NUL argv
bytes/base64, and checks unchanged start-time identity/path/argv across hashing. No default
registry executable is substituted: a headless launch can select headless_shell rather than
the full Chrome path returned by chromium.executablePath(). Unsupported commands, missing
/proc data or identity changes remain explicit failures; there is no silent fallback or new
--enable-automation flag. The original browser action/hook module and prepare script remain
byte-identical to b221. Only metadata custody and the new exact workflow branch/artifact name
change. This is a new reviewed harness version, not a rerun of the failed source.
