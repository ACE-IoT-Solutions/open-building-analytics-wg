# Published Source admission acceptance

Deployment 49371761664 published commit `89d6011aa19553ca8f46ae1aef8a6020a26c7456`. All 12 maintained public checks passed, including all 413 Source witnesses and exact worker metadata, native captures, microsecond clocks, CSV exports, reserved equipment labels and local evaluation without extra requests. The canonical probe separately passed 1,005 raw/confirmed/summary cases, all 16 complete CDL clipboard copies, all 16 original input downloads and the interactive boundary. The About page credits ACE and welcomes other organizations.

Before/after catalog and conformance bytes are exact; hashes and the 171 verified cells/15 Source CDL gaps are in acceptance.json. These are HTTPS functional checks, not a new general performance claim. The first main-branch timing failure and its unchanged successful rerun are retained in the sibling main-ci directory.

The executed scripts/configuration and exact canonical fixture payload are retained. Paths in `executed-*` and the original configuration are historical. `canonical-check.mjs` resolves its fixture relative to itself and its output through `OBA_PUBLIC_RECEIPT_DIR` (default: this directory). Run it from a checkout with browser dependencies installed and the pinned commit available:

```sh
OBA_EXPECTED_COMMIT=89d6011aa19553ca8f46ae1aef8a6020a26c7456 OBA_PUBLIC_RECEIPT_DIR=/tmp/oba-public-recheck node PATH_TO_RECEIPT/canonical-check.mjs
```

Create the output directory first. The public site must still serve the pinned commit; this snapshot deliberately rejects another deployment. Reuse the three maintained specs from the receipt with their recorded repository path prefix and run from that checkout’s web directory, where their file fixtures resolve. The original preparation script records the exact invocation setup. No external dependency directories are included.
