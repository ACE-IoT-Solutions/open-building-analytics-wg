# Public 87-card acceptance

GitHub Pages serves commit `d1ce2ade94a96bd7c8af7275d297f7bd96a91290`.
Deployment run 49514430592 passed all 162 browser checks and mounted-base acceptance.
The original APAR 2,000-row, five-warmup/25-measurement budgets remain unchanged:
maximum worker p95 was 3.8 ms; chart p95 was 5.1/4.8 ms with all 3,998 segments.

Actual public-browser acceptance passed 41 checks without skips or retries. This
includes all 351 APAR outcomes, all 413 original Source-profile outcomes, all 179
successful six-screen outcomes and four typed arithmetic refusals, qualified CSV,
snapshot invalidation, privacy, mobile accessibility and unavailable-family guards.
The independent canonical driver passed all 1,005 cases, sixteen exact CDL source
copies and sixteen original vector downloads, with no browser page errors.

The first canonical driver stopped before its browser checks because this new
adapter expected the six screens' CDL entries to be unavailable rather than not
expressible. The corrected expectation follows the pinned cards. The original
failure, corrected driver and unchanged fixtures are retained. The product was not
modified to correct the verifier.

The public matrix has 239 verified, 240 not implemented and 43 not expressible
cells across 87 cards. Native Python/Rust availability covers 65 conditions;
content-review states and per-target limitations remain separate. This evidence
does not claim registry publication or completion of the remaining workplans.
