# Source differences and unfinished decisions

These are static source observations at16b34032, not a completed83-twin or89-SQL
numerical differential. The preserved `upstream/sql/fdd/KNOWN_DIFFERENCES.md` is the
upstream disclosure witness; each contract supplies exact compute/SQL locators.

| Issue | Source evidence and consequence | Required independent comparison |
| --- | --- | --- |
| SV-RATE | SQL two consecutive instantaneous hourly exceedances; pandas role-profile median, context, noise, persistence and extreme-event behavior. SQL `persistence_min` has no effect. | Separate algorithm identities and timestamp expectations; one matched total hour is insufficient. |
| VAV-REHEAT | Upstream reports pandas600s operational startup absent from SQL, visible on standing faults at startup; retired into COIL-PERF upstream. | Freeze fan-start inputs and per-timestamp expectations for each variant. Never replace original SQL or move expected windows. |
| Startup and mode | Upstream explicitly says default startup/mode equivalence is incomplete. SQL ROWS banks differ from physical elapsed-time inference. | Each source safeguard, first sample already on, null proof, poll conversion and gap interaction. Zero-delay parity fixtures do not establish default parity. |
| FCU aggregate-only | FCU-DEADBAND, FCU-MODE-CYCLE, FCU-SENSOR-NULL do not implement configurable confirmation despite exposed metadata controls. | Explicit unsupported-control decision. Do not apply generic confirmation or label a nonzero knob effective. |
| Sensor sweeps | Per-series UUID outputs, role/unit allowlists, stale-only silence, point-specific overrides and bounded as-of proof differ from a simple wide role frame. | Duplicate-role point isolation, unsupported units, off-grid proof, exact silence edges and completely silent bound points. |
| Registry versus SQL | `undeclaredSqlRoles` is computed per contract; some registry pandas_function fields are absent although cookbook registrations exist. | Use actual registration/compute locators and full template inputs. Do not count metadata absence as missing twin or optional role as automatically ignorable. |
| Notebook variants | Math objects are explanatory variants copied from pinned literal data. They do not override SQL CASE ordering, branch equality or NULL propagation. | Peer-read each complete predicate and compare exact equations before card authoring. |
| Source runner rewriting | FCU-SENSOR-NULL comments specify zero-hour rewrite when zone sensor column is absent. Other optional columns and role aliases rely on caller/runner input preparation. | Pin any selected adapter behavior explicitly; distinguish missing column from mapped all-NULL point. |
| Utility proxy | Monthly utility deviation yields720h per failed bill; interval MAE yields a single720h proxy. Covered hours and fault percentage are NULL. | Type as proxy analytics, preserve empty/join/billing behavior, and independently derive scalar results. Do not claim measured duration or diagnostic twin. |
| Summary vocabulary | AVG-ZONE-TEMP is sample statistics; ZONE-COMFORT-PCT is elapsed in-band share; FAN-RUNTIME-HOURS uses command; FAULT-ELAPSED-HOURS is a zone-band rollup. | Separate output contracts, denominator/NULL controls and no invented shared fault-mask interface. |

The source's documented stress/parity numbers are upstream reports, not freshly verified
results. High false-positive disclosures and their exact affected rule identities need
per-ID review before teaching pages are admitted. No external issue/contact action occurs.

Only Open-FDD MIT implementation witnesses are reviewed here. Neither the notebook's
standards references nor source role patterns constitute full licensed Guideline36 review.
LBNL remains a separately qualified illustration source, not an arithmetic oracle for this
packet. No observational data, copied licensed clauses or source-generated expected values
are added.
