# CHW-1 browser bridge source

This additive bridge exposes named native preflight and whole-request CHW evaluation.
The fixed physical gate precedes selector conversion and payload operations. Genuine
Uint8Array views are copied as bytes; scalar JavaScript text is scanned before UTF-16
conversion. Invalid payload kinds use the existing native strict-JSON refusal. Native
aggregate and diagnostic envelopes stay complete, including optional source SQLSTATE.
The generic browser sample route also identifies the separate CHW aggregate route.

Four tests execute the actual inline-JS snippet against invalid Unicode, foreign and
detached views, invalid UTF-8 bytes, source-buffer mutation and hostile getters/proxies.
All pass, as do three existing Rust host library tests, Rust 1.85 strict Clippy and
formatting, TypeScript, focused ESLint and the worker boundary check. Independent
source review is clear; its exact receipt and first logs are retained unchanged.

These checks do not execute the compiled WASM exports. The current browser package
remains the older artifact. Physical preaccess, complete 66-case WASM/worker results,
worker ownership, workspace interaction and browser verification remain pending after
the shared metadata/authority recut. No new global/sample capability is admitted.
The rules remain educational reference screening, not commissioned controls.
