# First combined optimized local browser run

This complete211-test local run used the real APAR positional-diagnostic build
and persistent economizer viewport changes. It completed with205 passes and six
failures in25.9minutes. All raw test outputs and the complete log are retained.
The APAR failure was r22 p9510.9ms; five older-page/accessibility checks timed out.
No budget, sample, source or assertion was changed to obtain another outcome.

The machine's power log independently shows repeated maintenance sleep/wake cycles
within the recorded run interval. The task-window event summary is retained in
power-events.json; personal battery/HID fields and the unrelated system log are
not distributed. The raw local system-log hash is recorded. This run's timing and
timeout observations are retained but are NOT accepted as a stable-host performance
or regression gate. No subset of its favorable timings is substituted for that gate.

The output-preserving optimization still needs the unchanged complete hosted-CI
browser run, on the explicitly pinned always-running Linux host. The diagnostic
append removes26000 repeated tree lookups per2000-row r01 fold; all351 full APAR
outputs and fresh2737 extracted-core/installed-CLI outputs remain exact. The
viewport change removes unnecessary full DOM reconstruction/extra worker reads,
while invalidating native marks and evaluating every original row with fresh params.
No test warmups, workload sizes, elapsed endpoints or thresholds were altered.
