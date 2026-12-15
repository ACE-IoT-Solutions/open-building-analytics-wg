# First hosted browser result — PR48

This preserves the first hosted web job for head `ea4dc00782f98a9ea0cd9c6c8ccd0a6a33deae83`,
run49611640502, job152782465291. The result is **210 browser checks passed, one failed**.
ECON-3's fixed2,000-row worker cohort used5 warmups and25 measured samples: median3.6ms,
p955.899999999906868ms against the unchanged strict `<5ms` budget. Other ECON worker p95s
were3.6,3.2,3.8,4.1 and3.2ms. APAR's maximum p95 was3.1ms; canonical worker p95 was0.8ms.
These measurements are observations, not an explanation of the failure or grounds for relaxing
its endpoint, budget, warmups or sample policy.

The [complete original artifact ZIP](_generated/artifact-16915975871.zip) is408,332bytes,
SHA256 `3ceac6570b637d51ce17ea179c67d599b10afc7925dc8289e1aedc0a79d00e07`, matching the
independently supplied Root witness. Its35 members are preserved without alteration under
[extracted](_generated/extracted/), including every timing sample, screenshots, literal outputs
and attachment copies. The [full decoded log](_generated/job.log.gz), raw API response, step
summaries, member hashes and [acceptance record](_generated/acceptance.json) retain exact first
results; no failed output was relabelled. All machine output remains under `_generated` rather
than modifying a validator to accommodate generated data.

Backend jobs and aggregate conformance succeeded. The hosted latency gate blocks this PR;
local artifact checks and earlier receipts keep their existing, narrower source scope. The
[PR description](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/pull/48) now
states the hosted failure explicitly. Root's performance agent is investigating source and
transport in its separate main59 tree. No unchanged cohort retry, scientific-input change,
native-code change, new-head push, merge, deployment, publication or dispatch was performed
for this preservation step. The push is held until Root coordinates the source investigation.
Any later Rust/WASM source fix requires fresh affected source/report/package proof.
