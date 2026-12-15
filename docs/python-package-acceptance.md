# Installed Python package acceptance

Run `uv run python scripts/python_package/acceptance.py --out /absolute/external/output`.
The output directory must be new and outside the repository. The driver builds an sdist,
extracts it, builds its wheel, and installs that wheel noneditably in a fresh Python 3.13
virtual environment. The consumer runs with isolated Python and an external working directory.
It checks every bundled raw card, package runtime/configuration file, LICENSE and NOTICE
against the source bytes, and checks that every imported OBA module belongs to the install.

Every admitted fixture runs through independent stdlib CSV and pandas round-trip transports,
with complete output parity including diagnostics and timeline. AIRCx uses its authoritative
literal JSON blocks and expected run lengths in both passes. Economizers additionally compare
CSV-decoded requests with their frozen literal requests and use the strict five-field comparator;
refusals must be whole-batch error envelopes. The receipt records counts per rule and hashes of
full outputs and expected bytes. Expected outputs are read-only.

The optional `--temporary-economizer` mode copies the fixture checkout outside the repository
and changes only the six Python capability statuses and paths in that copy. It verifies the
installed positive package, the ordinary conformance CLI and the ordinary core-vector tests.
It does not change production cards or authorize capability admission. The normal CI command
uses the real production catalog. At this evidence stage, its six economizers remain unavailable.

Rules are educational reference screening logic, not commissioned controls.
