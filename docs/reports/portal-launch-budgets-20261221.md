# Source runtime launch timing budgets

The owner authorized a modest relaxation of the remaining performance requirements
on 2026-12-21 to enable the portal launch. The deployment stays on Ubuntu; its
correctness, conformance, export, lifecycle, accessibility and publication gates
remain required.

For the complete 2,000-row schedule/runtime and RESET/TRIM browser campaigns:

| Measurement | Original target | Launch p95 limit |
| --- | --- | --- |
| Native worker round trip | 5 ms | strictly below 8 ms |
| User edit to complete 200-row DOM | 16.7 ms | strictly below 33.3 ms |

The UI limit allows two 60 Hz frame intervals. This is a release threshold for
these two JSON-based runtime families on shared CI hardware; it is not a claim
that their original timing targets passed on Ubuntu. Other families retain
their existing limits. Raw timing artifacts record both `budgetMs` (the launch
limit) and `targetMs` (the original target).

The five worker warmups, all 25 worker observations, all 20 UI observations,
nearest-rank p95 calculation, full native requests, complete-field DOM checks,
100,000-row capacity checks and exact exports are unchanged. There are no retries,
discarded outliers, skipped correctness checks or rewritten historical receipts.
The original targets remain follow-up optimization goals. This owner-authorized
launch exception supersedes stricter timing statements for these two families in
earlier workplans and the preceding browser repair report; preserved historical
qualification evidence is unchanged.
