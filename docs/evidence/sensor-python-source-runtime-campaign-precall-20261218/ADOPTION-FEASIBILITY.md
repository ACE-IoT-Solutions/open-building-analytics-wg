# Dependency adoption remains separate from prototype matching

The prototype authenticates the actual installed Source payload through full
METADATA/WHEEL/RECORD bytes and per-file hashes. Its selected distributions are
pandas3.1.2, NumPy2.5.5, python-dateutil4.0.0 and tzdata2025.2. The installed native
extensions and licenses are closed by the 4,246-file inventory. The Source
NumPy wheel metadata is CPython3.13/macOS14 ARM64; pandas is CPython3.13/macOS11
ARM64. These are observed installed metadata tags, not PyPI-origin proof.

No original compressed wheel ZIP hash for these four distributions is established
by the retained inventory. Expanded uv cache locators and matching metadata are
available in the frozen wheel-origin-and-cache-locators.json, but their names,
symlink targets and metadata do not authenticate a compressed upstream artifact
or establish complete cache payload equality. No download, cache mutation or
new wheel reconstruction has been performed for this proposal.

Consequently the RECORD-authenticated prototype is a sound isolated experiment
with the already used Source substrate, but is insufficient by itself for a
standard reproducible lockfile adoption. A later reviewed step must identify an
actual installable artifact, preserve its exact bytes/hash/license/platform tags
and origin evidence, then verify its installed payload against the qualified
Source payload. A separately manufactured local wheel would be a new artifact;
it must not be represented as the original PyPI wheel or silently substituted.
Linux/Windows and other Python/platform wheels require their own identities and
relevant verification; macOS ARM64 evidence alone does not establish those.

The project currently admits pandas>=2.2 and Python>=3.13, so no source/spec
requirement found mandates2.3.3. This does not justify changing uv.lock from
version strings alone. The retained15 native dependencies, optional pytz presence,
Source options and TZDATA ownership must remain explicit in any final environment.

After artifact review, final integration must use the current Root package and
metadata, ordinary97/3405 and four Python profiles441 plus relevant package,
types and public-boundary checks. Updating root pyproject/uv.lock also changes the
SQL provenance digest, even without SQL numerical changes. Reports require honest
current-source qualification and cannot be restamped. No shared dependency,
lockfile, environment or report changes are proposed or executed by this packet.
