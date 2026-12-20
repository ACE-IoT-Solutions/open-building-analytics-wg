"""Build-hook metadata assembly, not a hatch build/install or scientific evaluation."""

from pathlib import Path
import runpy
import hashlib
import shutil
from types import SimpleNamespace

import pytest

from conformance.tests.chw_authority_v4_support import current_context
from conformance.tests.test_minimum_oa_profile import build_qualified_context
from scripts.chilled_water import authority_v4 as chw
from scripts.minimum_oa import authority_v3 as oa

ROOT = Path(__file__).resolve().parents[2]
REFUSALS: tuple[type[Exception], ...] = (RuntimeError, OSError)


@pytest.mark.parametrize("module,slug", [("chilled_water", "chw-1"), ("minimum_oa", "oa-1")])
def test_source_guard_survives_sdist_extraction_but_is_omitted_from_wheel(module, slug, tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    build = current_context if module == "chilled_water" else build_qualified_context
    source = build(source)
    authority = chw if module == "chilled_water" else oa
    package = source / "packages/python"
    build_hook = runpy.run_path(str(ROOT / "packages/python/hatch_build.py"))
    method = build_hook["CustomBuildHook"].bundle_profile
    pinned = build_hook["PROFILES"][module][2]
    hook = SimpleNamespace(
        target_name="sdist", _oa_resource_stage=SimpleNamespace(name=str(tmp_path / "stage1"))
    )
    bundled = "bundled-" + module.replace("_", "-")
    includes = {}
    method(
        hook,
        package,
        source,
        True,
        source / "rules",
        includes,
        module,
        bundled,
        slug,
        pinned,
    )
    sidecar = bundled + "-source-tooling/" + authority.TEST_SOURCE
    assert sidecar in includes.values()
    path = next(Path(path) for path, destination in includes.items() if destination == sidecar)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == authority.NEW_TEST_SHA
    extracted = tmp_path / "extracted"
    for path, destination in includes.items():
        target = extracted / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    native = Path("src/open_building_analytics") / module / "source/_generated"
    shutil.copytree(package / native, extracted / native)
    rules = extracted / "bundled-cards/openfdd" / slug
    rules.mkdir(parents=True)
    shutil.copyfile(source / "rules/openfdd" / slug / "card.yaml", rules / "card.yaml")
    assert not (extracted / authority.TEST_SOURCE).exists()
    wheel = {}
    hook.target_name = "wheel"
    hook._oa_resource_stage.name = str(tmp_path / "stage2")
    method(
        hook,
        extracted,
        tmp_path / "absent-repository",
        False,
        extracted / "bundled-cards",
        wheel,
        module,
        bundled,
        slug,
        pinned,
    )
    assert wheel and all("source-tooling" not in destination for destination in wheel.values())
    (extracted / sidecar).unlink()
    with pytest.raises(REFUSALS):
        method(
            hook,
            extracted,
            tmp_path / "absent-repository",
            False,
            extracted / "bundled-cards",
            {},
            module,
            bundled,
            slug,
            pinned,
        )
