# First latency campaign after atomic presentation

The first explicitly quiet campaign against candidate 2b600aec ran all four rules once with one worker and no retries. All four complete 2,000-row native worker p95 values pass 5 ms. All four complete-source-input-to-200-row, five-field DOM p95 values still fail 16.7 ms.

| Rule | Worker p95 ms | UI p95 ms |
|---|---:|---:|
| SCHED-1 | 3.4 | 21.7 |
| SCHED-247 | 2.9 | 18.1 |
| SCHED-MOTOR-OFFHRS | 3.5 | 23.5 |
| SHORT-CYCLE | 3.1 | 17.9 |

Each cohort retains every original sample: five warmups then 25 worker measurements and 20 UI measurements. Every UI request shifts all original timestamps; all 1,000 displayed cells must match hand expectations before completion. Raw precision, first assertion failures and contexts are retained. The campaign continued through all four rules; no outliers were removed or unchanged retries performed. The prior pre-optimization failures remain separately preserved.

All 50,976 captured tracked-source, package and frozen-distribution files retain identical bytes across the campaign. Independent lifecycle peer review is included. This is evidence of remaining UI performance work, not a passing performance claim.
