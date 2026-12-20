# Terminal-setback native profile qualification

The named `openfdd-vav2-pandas-16b34032-v1` Python profile now has an actual
installed-package run of its fifteen independent Source observations. This covers
the named profile only. Global implementations remain unavailable, and this does
not establish full-domain equivalence or commissioned controls.

`uv build --package open-building-analytics` built a source distribution and a wheel
from that source distribution. The wheel was installed into a fresh virtual environment
with the repository's locked dependencies. The existing `conformance.profile_runner`
executed the installed public API with a fresh raw-output directory, recording actual
outputs before loading expected values. All fifteen comparisons passed without warnings.
The runner's module path was under the new environment's `site-packages`, not the checkout.
Python was 3.13.14, pandas 2.3.3 and NumPy 2.3.4.

- `.gitignore`: SHA-256 `684888c0ebb17f374298b65ee2807526c066094c701bcc7ebbe1c1095f494fc1`.
- `open_building_analytics-0.1.0-py3-none-any.whl`: SHA-256 `f99656c499776058e5a67b919c0161f8f02471d176338740eb1e904b80c7d9b0`.
- `open_building_analytics-0.1.0.tar.gz`: SHA-256 `19cda4489ee688930be043edeafe3ff0f3bef686806a9641f3d66f3cbca8fd73`.

The existing [membership manifest](../../spec/evaluation-profiles/_generated/terminal-setback-v1.json)
pins requests and independent expectations. The [saved native report](../../conformance/profile-results/terminal-setback-python.json)
was produced by the run, not restamped. Its digest covers the card, native source,
bundled resources, shared metadata and report tooling. The manifest's historical
source-stage `nativeQualification: unverified` declaration is retained; the later
native result is assessed separately, as evidence rather than a source-review promotion.

Report validation requires exact membership and Level 2 results. Missing evidence stays
unverified; changed inputs are stale; malformed or failed comparisons fail. Only a complete,
current passing report can verify the named profile. Metadata inspection does not import
or execute the SDK. Negative tests exercise missing, duplicate, unknown, cross-rule,
wrong-manifest, wrong-level, wrong-type and contradictory results, plus stale and failed
reports alongside a good report.

Build artifacts, locked requirements, runtime details and raw observations are retained
locally at `/Users/acedrew/aceiot-projects/oba-pages-release-20261220/terminal-setback`.
They are ordinary runner outputs; no new evidence packet format was introduced.
The earlier [source-only checkpoint](../evidence/terminal-setback-native-20261219/README.md)
remains historical and does not claim this later execution.
