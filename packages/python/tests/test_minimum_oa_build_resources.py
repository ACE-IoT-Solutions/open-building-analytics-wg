"""Declared packaging-custody controls; no evaluator or build executes here."""

import importlib.util
from pathlib import Path

import pytest


def hook_module():
    path = Path(__file__).resolve().parents[1] / "hatch_build.py"
    spec = importlib.util.spec_from_file_location("oa_resource_hook", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "bundled,source",
    [("bundled-cards", "rules"), ("bundled-minimum-oa", "."), ("bundled-chilled-water", ".")],
)
def test_sdist_inside_checkout_owns_its_resources(tmp_path, bundled, source):
    hook = hook_module()
    repository = tmp_path / "checkout"
    (repository / "spec").mkdir(parents=True)
    (repository / "spec/VERSION").write_text("0.5.0\n")
    package = repository / "extracted/package"
    own = package / bundled
    own.mkdir(parents=True)
    chosen = hook.owned_resource_root(package, repository, False, bundled, source)
    assert chosen == own
    # The deliberately missing bundled member remains missing even if the
    # ancestor checkout has it. A subsequent actual build must fail reading it.
    ancestor_member = repository / "rules/openfdd/oa-1/card.yaml"
    ancestor_member.parent.mkdir(parents=True)
    ancestor_member.write_text('{"mustNotBeBorrowed":true}\n')
    member = (
        "openfdd/oa-1/card.yaml" if bundled == "bundled-cards" else "rules/openfdd/oa-1/card.yaml"
    )
    with pytest.raises(FileNotFoundError):
        (chosen / member).read_bytes()
    own.rmdir()
    with pytest.raises(RuntimeError, match="Missing artifact-owned resource closure"):
        hook.owned_resource_root(package, repository, False, bundled, source)
