# Keep aggregate OA metadata outside canonical execution

The actual `openfdd.oa-1` card has a procedural `minimumOutdoorAir` pipeline.
The portal's `isCanonicalRule` omitted that pipeline from its exclusions. A real
Vite-loaded regression test first demonstrated the bug: the helper returned true.

The fix adds the same exclusion to the TypeScript `CanonicalRule` type and its
runtime type guard. The regression loads the actual OA and G36 FC01 card files,
checks OA is excluded, checks the canonical card remains included, and preserves
all six OA global capabilities as NIM. It does not substitute a mocked worker or
perform fault evaluation. All profile records and scientific inputs remain unchanged.

After the source correction, all **100 frontend tests**, ESLint, Vue TypeScript,
the domain boundary check and a separate Vite production compilation passed.
The Vite check compiled the existing content dataset; it did not regenerate
content or establish a new WASM/browser qualification. The usual large-chunk
advisory remains unchanged.

Type compilation used the actual qualified declaration package in the retained
integration tree. All 14 binding-source files match this source exactly; the
copied declarations and hashes are in the receipt. The temporary dependency link
was removed. The earlier missing-generated-package type-check setup failure is
retained, as is an initial wrong-relative-test-path setup failure before the
first genuine regression assertion. No unchanged failing test was hidden.

`receipt.json` records scope and source identity. Generated logs, the first failed
assertion, static-build file hashes, exact declarations and the narrow source
patch are preserved in `_generated/`. No native science, capability admission,
registry application, publication or performance threshold changed.
