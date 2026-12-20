"""Named campaign scoping/reuse mechanics; fixture rows are not qualification."""

import json
import sys

import pytest

from conformance import profiles
from conformance.incremental import run_profile
from conformance.tests.test_evaluation_profiles import build_context, report


@pytest.fixture(scope="module")
def profile_root(tmp_path_factory):
    return build_context(tmp_path_factory.mktemp("scoped-profile-cache"))


def test_named_fingerprint_ignores_unrelated_definitions_and_registry_records(profile_root):
    root = profile_root
    before = profiles.profile_digest(root, "python", profiles.SZVAV)
    unrelated = root / "rules/unrelated/new/card.yaml"
    unrelated.parent.mkdir(parents=True)
    unrelated.write_text(json.dumps({"id": "unrelated.new", "revision": 42}))
    registry_path = root / profiles.REGISTRY
    original = registry_path.read_bytes()
    registry = json.loads(original)
    other = next(key for key in registry["profiles"] if key != profiles.SZVAV)
    registry["profiles"][other]["sha256"] = "0" * 64
    registry_path.write_text(json.dumps(registry))
    try:
        assert profiles.profile_digest(root, "python", profiles.SZVAV) == before
    finally:
        registry_path.write_bytes(original)
        unrelated.unlink()


def test_profile_reuse_keeps_complete_membership_and_reexecutes_failed_rows(profile_root):
    root = profile_root
    fixture = root / "mechanics-report.json"
    fixture.write_text(json.dumps(report(root)))
    script = root / "profile_fixture.py"
    script.write_text(
        "import pathlib, sys\n"
        "pathlib.Path(sys.argv[1]).write_bytes(pathlib.Path('mechanics-report.json').read_bytes())\n"
        "with pathlib.Path('profile-executions.txt').open('a') as log: log.write('executed\\n')\n"
    )
    command = [sys.executable, str(script), "{out}"]
    out = root / "profile-cache.json"

    def run():
        return run_profile(root, "python", profiles.SZVAV, out, command, runtime="fixture-runtime")

    assert run() == 0
    original = out.read_bytes()
    assert run() == 0
    assert out.read_bytes() == original
    assert (root / "profile-executions.txt").read_text().splitlines() == ["executed"]
    value = json.loads(out.read_bytes())
    value["results"][0].update({"pass": False, "differences": ["mechanics failure"]})
    out.write_text(json.dumps(value))
    assert run() == 0
    assert len((root / "profile-executions.txt").read_text().splitlines()) == 2
