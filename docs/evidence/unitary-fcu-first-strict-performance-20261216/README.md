# First strict five-rule FCU campaign

The first explicitly quiet campaign ran each rule once, with zero retries, against the frozen positive artifact and source a5837d41. All five workers fail the unchanged 5 ms p95 budget and all five complete UI endpoints fail 16.7 ms. Worker/UI p95 milliseconds: FC1 23.6/29.3; FC2 26.0/34.1; FC3 26.7/33.2; FC4 30.2/37.3; FC5 30.7/39.1.

Every original sample is retained: five warmups followed by 25 worker measurements and 20 UI measurements per rule, 225 measured samples overall. Every UI sample reaches both complete 200-observation and 200-segment panels, matching every native field and index against independently reviewed hand facts after shifting every original timestamp. No output, cohort, evaluation step, budget or sample is reduced. Worker raw measurements are saved before UI timing.

All 50,026 captured source, reports, tests, cohorts, hardware bindings, global and positive WASM packages and actual frozen distribution files remain identical afterward. Independent harness review and exact first logs/contexts are archived. Source changes, retries and global admission remain pending diagnosis and review.
