# Frozen Markdown link origins and generated capture locations

The final local link gate found twelve archived notes whose relative API link
still correctly referred to the original rule path, but could not resolve from
the archive directory. Their bytes and existing custody hashes are unchanged.
The new explicit preimage-link-origins.json records each archived path, original
source path and exact SHA256. The checker verifies the pinned archive before
checking every link relative to the original source. It grants no directory
exemption and still rejects missing targets, changed preimages, missing origins,
foreign paths and broken ordinary documents. Eight adversarial controls pass;
all repository Markdown links now resolve. Python types and Ruff also pass.

The first remote cards job separately identified the two actual355 raw JSON
captures as exceeding the authored-file limit. These generated test outputs were
moved, byte for byte, into browser-acceptance/_generated/cohort2-results. The
location overlay preserves the original manifest and records every old/new path
and unchanged hash. The authored-file checker itself and its limits were not
changed. The first CI job log and local first failure remain here and in the
location overlay. The complete authored-file gate now passes.

These corrections change documentation-link validation, explicit archive origin
metadata and generated artifact locations only. No native runtime, fixture,
expectation, capability, timing sample or scientific input changed. The seven
native report digests remain valid. The post-build web unit run also passes all
71 tests against the registered generated catalog.
