"""Architecture boundaries matter for pinned native R qualification images."""

import json
from pathlib import Path

import pytest

from scripts.r_runtime import runtime_image

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("version", ["4.6.2", "4.5.3"])
def test_native_image_selection_preserves_arm_and_selects_distinct_amd64_pins(version):
    lock = json.loads((ROOT / "packages/r/container/runtime-lock.json").read_bytes())
    arm = runtime_image(lock, version, "aarch64")
    assert arm == runtime_image(lock, version, "arm64")
    assert arm in {lock["current"]["image"], lock["previous"]["image"]}
    x86 = runtime_image(lock, version, "x86_64")
    assert x86 == runtime_image(lock, version, "AMD64")
    assert x86 != arm


def test_foreign_architecture_or_unpinned_version_cannot_use_a_fallback_image():
    lock = json.loads((ROOT / "packages/r/container/runtime-lock.json").read_bytes())
    with pytest.raises(ValueError, match="Unsupported"):
        runtime_image(lock, "4.6.2", "riscv64")
    with pytest.raises(ValueError, match="unique pinned"):
        runtime_image(lock, "99.0.0", "x86_64")
