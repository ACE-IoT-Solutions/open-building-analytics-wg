# First strict schedule/runtime latency campaign

The first explicitly quiet campaign ran all four rules once against the frozen dc7f6811 shipping artifact, with one worker and no retries. All four 2,000-row worker p95 values pass the unchanged 5 ms budget. All four source-input-to-complete-200-row, five-field DOM p95 values fail the unchanged 16.7 ms budget.

| Rule | Worker p95 ms | UI p95 ms |
|---|---:|---:|
| SCHED-1 | 3.4 | 22.6 |
| SCHED-247 | 2.9 | 19.3 |
| SCHED-MOTOR-OFFHRS | 3.5 | 24.2 |
| SHORT-CYCLE | 3.2 | 21.6 |

Every worker cohort retains all 25 samples after five warmups. Every UI cohort retains all 20 samples; each source edit shifts every original timestamp and equipment identity, and completion checks every displayed field against independent hand expectations. All samples remain in the receipt with their actual precision; none were removed. The campaign continued through all four failures. No unchanged retry occurred.

Before/after inventory compares all 50,969 tracked-source, WASM package and frozen distribution files with zero byte changes. The archive retains independent cohort review, exact logs, complete raw measurements, failure contexts and inventories. Functional source/capacity passes remain separately recorded. UI performance remains an open implementation requirement.
