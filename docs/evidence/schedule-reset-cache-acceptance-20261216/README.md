# Combined schedule and RESET cache acceptance

The first campaign for combined source fb49667a passes all seven original
performance tests, without retries or changes to histories, fields, endpoints,
sample counts or limits. All 51,016 frozen source/package/build/report hashes
match afterward. All 250 original measurements and their attachment copies are
preserved in the [generated archive](_generated/first-campaign.tar.gz).

| Rule | Worker p95, ms | Complete 200-record DOM p95, ms |
|---|---:|---:|
| RESET | 2.8 | 7.5 |
| TRIM | 2.6 | Shared RESET/TRIM component measured above |
| SCHED-1 | 3.4 | 8.8 |
| SCHED-247 | 2.9 | 8.3 |
| SCHED-MOTOR-OFFHRS | 3.3 | 9.2 |
| SHORT-CYCLE | 2.9 | 8.1 |

Limits remain strictly below 5 ms worker and 16.7 ms DOM. Worker cohorts retain
five warmups and 25 measured samples; DOM cohorts retain 20 samples. The original
100,000-row capacity, last-row access, complete export and zero outbound request
check also passes. This is local acceptance, not hosted or public 116-card acceptance.

The cache-only merge also passes the production build, types, worker boundary,
lint, 86 Node tests and 12 targeted browser checks, including all 525 schedule
source outcomes and RESET ownership/lifecycle. The native WASM remains byte-exact
with the preceding combined artifact. All seven reports remain current and every
authored source in the three previously extracted crate artifacts still matches.
Their [earlier complete SDK and browser evidence](../schedule-reset-owner-integration-20261216/README.md)
retains its original scope; numerical suites and unchanged schedule 100k window
traversals were not repeated merely for a presentation cache.

[receipt.json](receipt.json) records exact measurements, hardware and custody.
The [manifest](_generated/manifest.json) pins all raw logs, samples, configuration
and before/after hashes. Generated machine evidence is exempt from authored
source length limits. Prior failed campaigns remain in their separate receipts.
These are educational reference screening rules, not commissioned controls.
