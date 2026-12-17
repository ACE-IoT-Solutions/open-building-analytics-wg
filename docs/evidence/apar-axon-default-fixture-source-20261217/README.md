# Exact APAR metadata in canonical CLI test fixtures

The canonical report guard fixture now preserves all28 canonical APAR card bytes instead of rewriting their Axon declarations to unavailable. Full compiled APAR card/source checks remain mandatory. Existing canonical guards explicitly select `g36.mzvav.*`; the unknown implemented-claim guard selects `test.*`. This prevents unrelated APAR351 calls during guard tests without weakening their failure assertions or adding an isolated-input bypass.

README wording now calls the implemented dispatcher normal rather than proposed. This source/test change does not itself qualify or promote current default metadata: the pre-admission physical positive/negative proof is dated separately, and fresh current-default compilation plus one combined59/1769 execution remain pending Root’s committed frozen source and explicit GO.

Root source-reviewed the two-file diff before commit. The first47 metadata/public/normal-boundary tests passed with zero skips; they execute no native scientific calls. Ruff check/format passed. No runtime/proof/authority/expected files changed. Actual prepared CLI guard tests will run in the fresh default artifact campaign, not as a substitute for it.
