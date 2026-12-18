# Proposed single actual-inspector smoke (non-timing)

Source-only checkpoint, not an executed result. This dedicated Playwright spec/config is outside
normal browser selection and does not import630spec/fixtures/stats/measureUI/measureWorker.
It selects exactly original fc02-healthy from the current253 fixture, checks the full input-file
SHA and performs empty selected profile → original request textarea fill → Evaluate once.
There is no boot/clear/export/window RPC, no seed, warmup, sample loop or timing statistics.

InspectorCapture starts before navigation. It must observe exactly one real constructor UUID,
one actual paused CDP target and independent fixed call contract
`{id:1,type:evaluate,outcome:success}`. Complete prefix, all required stages, main bounds,
first-prelude immutable profiler token and exactly one post-quiescence stop acknowledgement are
required. CPU profiles/trace/raw metadata are retained for transport coverage only; process cold,
import/bootstrap parsing CPU, private Rust stages and exclusive native attribution are unclaimed.

A passive test listener retains the bounded healthy snapshot (maximum two replies before refusal),
without changing worker functions/payload or any app API. Token aside, every snapshot field is
compared with a display-only projection of the ORIGINAL independent full envelope; every table
header/row/cell is checked. No expected science is calculated. V8-serialized replies preserve
primitive distinctions/signedzero; readable JSON is explicitly not exact native-wire bytes.
Full raw native bytes/all-window/lifecycle proof is the separate completed functional campaign,
not this one-RPC smoke. Test teardown closes its page after inspection; this is no630seed.

After parent source review and separate smoke GO, proposed command from Root/web:

```sh
SZVAV_INPUTS=/var/folders/pw/ms0yjfhd5ns58xt3d9fk_67r0000gn/T/oba-szvav-browser-inputs-23flaipb/inputs253.json \
SZDIAG_SMOKE_INPUT_SHA256=9d32586cf914132c109b4316761396b427f9ecc8e5b2155a081b197981236b37 \
SZDIAG_SMOKE_OUT=/tmp/oba-szdiag-inspector-smoke-FIRST-20261217 \
SZDIAG_SMOKE_GO=FIRST_NON_TIMING_INSPECTOR_SMOKE \
SZVAV_BASE_URL=http://127.0.0.1:4330 \
node_modules/.bin/playwright test -c playwright.unitary-szvav-inspector-smoke.config.ts
```

The output directory must not exist. workers1/retries0, one test only; retain every first result.
Current source-only checks: strict TypeScript including smoke spec/config, scoped ESLint and all
50synthetic metadata tests PASS. No actual browser/native/build/timing calls made here.
