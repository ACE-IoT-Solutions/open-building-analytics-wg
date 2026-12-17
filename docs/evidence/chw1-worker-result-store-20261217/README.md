# CHW browser result retention and presentation

The new output validator preserves all native aggregate fields, exact decimal
strings, nullable source identities and physical identities. It checks the full
output shape, including CHW's optional source SQLSTATE. It never parses a request
or converts scientific output to JavaScript numbers.

The result store retains complete original request and native JSON bytes/text,
with the parsed output graph in worker scope. Views return copied windows of at
most 200 groups. Session tokens isolate results; stale or invalid reads release
the current result. Bound-null, empty batch and complete refusal stay distinct.
All native groups remain reachable and full exports preserve the original JSON.

Six tests pass, covering all 66 frozen expected envelopes, a 403-group output
fixture, every page and exact export, byte ownership, stale-result invalidation
and malformed output refusal. The 403-group fixture tests presentation mechanics;
it supplies no scientific or throughput evidence. TypeScript, focused ESLint,
Prettier and the worker boundary check pass. An independent source review is clear.

These modules are not yet wired to a worker or page. Compiled native admission,
actual worker lifecycle, workspace interaction, browser accessibility and timing
remain pending. No rule capability or conformance report changes in this step.
The rules remain educational reference screening, not commissioned controls.
