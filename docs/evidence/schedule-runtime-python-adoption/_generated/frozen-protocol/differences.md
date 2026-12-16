# Disclosed source and adapter differences

These are source-reading findings, not measured numerical differential coverage. The PG17.12
profile governs future source-faithful candidates; pandas is an independently pinned witness,
never a reason to silently change the SELECT. No observed parity claim is made.

| ID / surface | Pinned witnesses and chosen treatment |
|---|---|
| SCHED-1 low default | Registry/SQL renderer use 20.5555556; cookbook function fallback 20.555556. Preserve each route. Passing registry params to pandas can remove this particular difference; compare both explicitly. |
| SHORT-CYCLE trailing hour | SQL uses inclusive RANGE 3599.999 seconds; pandas rolling("3600s") is left-open at exactly3600. Event ages in (3599.999,3600) count only in pandas. Microsecond ingress and dedicated controls are required. Do not call both simply an exact hour. |
| All scalar formatting | Renderer final replacement uses _format_value, not its separate six-decimal _num helper. Freeze actual literals; defaults and values between six-decimal grid points must not be rounded by a native adapter. |
| All summary numbers | pandas finalize_result rounds fault_hours and fault_pct to two decimals, returns pct0 on zero denominator and status from fault sample count. SQL returns unrounded aggregation and NULL for zero denominator, with no universal status. Preserve SELECT summaries and disclose pandas display rounding/endpoint status separately. |
| SHORT-CYCLE coarse coverage | pandas compute stores short_cycle_covered_hours in attrs; runner finalize_result does not pass that as pct_mask, and retains generic hours denominator. SQL excludes nonfault coarse rows and null chosen-proof rows. Require explicit coarse/null denominator cases; the attribute alone is not proof of output equivalence. |
| SCHED-247 denominator | pandas _sched247 records proven hours, but generic finalize_result uses whole frame's elapsed active time absent a separate mask. SQL divides fault time by proven ON+OFF. Cases with unknown rows are needed; metadata equalities do not prove aggregate parity. |
| MOTOR all unknown | SQL gives fault0/coverage0/pctNULL; pandas finalize_result's zero-denominator percentage is0. Unknown occupancy strings are occupied in both compute witnesses; NULL differs from an unknown label. |
| Renderer versus registry | Tuner API uses confirm_min minutes; registry uses confirm_seconds. Explicit conversion only; reject supplying the other API's key. SCHED-MOTOR registry kinds ahu/chiller differ from renderer kinds ahu/chiller/boiler/heatpump. This protocol selects registry kinds and preserves both source lists. |
| SCHED-247 roles | Registry optional list is narrower than SQL's actual nine-role proof list. Permit and declare all actual SQL roles, including chiller current; do not infer sensors from the required_roles empty list. |
| Input schema | Original SELECT needs fixed history columns; pandas uses column membership. This protocol materializes absent roles as typed NULL, records presence, and refuses unknown roles/duplicates. Missing columns in an unadapted SELECT still produce a source error, not an evaluated healthy case. |
| Timestamp input | pandas helpers accept naive timestamps/non-datetime row-count fallback; SQL requires timestamps. This protocol accepts strict UTC microseconds only. Per-equipment duplicate SQL ordering and nonzero sub-microsecond rounding are refused as proposed adapter limits; extra zero fractional tails and times shared by different equipment remain valid. SQL itself can execute/round those inputs. |
| Ancillary metrics | pandas SCHED-247 includes pressure inference, proof confidence, conflict metrics and diagnostic rounding. They are outside the original SELECT output and do not OR into its predicate. |
| Native numeric arithmetic | PG EXTRACT/numeric sums and float8 input comparisons have their original types. Preserve decimal parameter text and PG17.12 scientific behavior; no reassociation, epsilon harmonization, saturating arithmetic or success-on-source-error. |

All four registrations are operational-gate exempt: OFF samples are observations needed by
these rules. `gate_off` vector kinds therefore demonstrate raw false/eligible OFF time, not
an invented kernel gate. SCHED-1 still covers unknown required-role rows; this is explicitly
weaker than physical assessment. A future site application may refuse a binding first, but
that is a separate adapter result with its own evidence, not a rewritten source verdict.
