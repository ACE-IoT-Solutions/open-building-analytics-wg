# SQL child paths survive a relative ordinary report location

The maintained ordinary SQL producer reached its first new source-rule case at
commit6949b8b42. It wrote request.json under a relative report directory, changed
its child working directory to that directory, and passed the same relative path
again. The installed CLI consequently looked for a doubled path and raised
FileNotFoundError before evaluating the request. The original request, command,
raw streams, exit and owned shutdown record are preserved beside this note.

The bridge now resolves its output directory before constructing request and
raw-diagnostic file arguments. Both installed CLI families receive absolute file
paths and an absolute working directory. It still preserves original request
bytes, refuses existing case output, records child bytes/exit before parsing,
and validates the rule/backend before touching the output path. This changes no
query, predicate, arithmetic, expected value, adapter result or artifact payload.

Four focused regression cases cover schedule and fixed families on both
PostgreSQL and DuckDB, with a relative path containing spaces and exact JSON
number lexemes. The fake child checks physical request bytes and every file path;
these tests do not execute a detector. Together with the existing three argument
configuration tests, all seven pass. Ruff lint/format, focused bridge type check
and git whitespace checks also pass. Current installed/native route conformance
is still pending a fresh source-pinned artifact and execution epoch.

The earlier ordinary attempt remains a failed epoch. Its saved AIRCx454 and
APAR351 DuckDB prefix is retained as partial evidence, never assembled into a
passing whole report. A maintained selector that matches exactly the twelve
new rules can establish their950 original cases per engine without repeatedly
running those unchanged families during intermediate repairs. The eventual
complete97-rule PostgreSQL and76-rule DuckDB refresh remains required.
