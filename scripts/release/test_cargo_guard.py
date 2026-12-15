"""Generated manifest and lock exemptions cannot hide different package contracts."""

from copy import deepcopy

import pytest

from scripts.release.cargo_guard import lock_metadata, normalized_metadata


def metadata(root):
    (root / "Cargo.toml").write_text('[workspace.package]\nversion="0.1.0"\nlicense="MIT"\n')
    package = root / "package"
    (package / "src").mkdir(parents=True)
    (package / "src/lib.rs").write_text("pub fn sample() {}")
    authored: dict = {
        "package": {
            "name": "example",
            "version": {"workspace": True},
            "license": {"workspace": True},
        },
        "dependencies": {"serde": "1"},
    }
    generated: dict = {
        "package": {"name": "example", "version": "0.1.0", "license": "MIT"},
        "dependencies": {"serde": {"version": "1"}},
        "lib": {"name": "example", "path": "src/lib.rs"},
    }
    return package, authored, generated


@pytest.mark.parametrize("field", ["version", "license"])
def test_workspace_only_metadata_change_rejected(tmp_path, field):
    package, authored, generated = metadata(tmp_path)
    normalized_metadata(tmp_path, package, authored, generated)
    value = '"0.2.0"' if field == "version" else '"Apache-2.0"'
    original = (tmp_path / "Cargo.toml").read_text()
    before = '"0.1.0"' if field == "version" else '"MIT"'
    (tmp_path / "Cargo.toml").write_text(original.replace(before, value))
    with pytest.raises(ValueError, match="Stale normalized Cargo package metadata"):
        normalized_metadata(tmp_path, package, authored, generated)


@pytest.mark.parametrize("mutation", ["dependency", "target", "extra-field"])
def test_generated_only_metadata_change_rejected(tmp_path, mutation):
    package, authored, generated = metadata(tmp_path)
    if mutation == "dependency":
        generated["dependencies"]["serde"]["version"] = "2"
    elif mutation == "target":
        generated["lib"]["path"] = "src/other.rs"
    else:
        generated["package"]["links"] = "unexpected-native-link"
    with pytest.raises(ValueError):
        normalized_metadata(tmp_path, package, authored, generated)


def test_lock_checksum_and_feature_subset(tmp_path):
    (tmp_path / "Cargo.lock").write_text("""version=4
[[package]]
name="example"
version="0.1.0"
dependencies=["dep"]
[[package]]
name="dep"
version="1.0.0"
source="registry+https://github.com/rust-lang/crates.io-index"
checksum="aabb"
""")
    import tomllib

    value = tomllib.loads((tmp_path / "Cargo.lock").read_text())
    lock_metadata(tmp_path, value)
    bad = deepcopy(value)
    bad["package"][1]["checksum"] = "ccdd"
    with pytest.raises(ValueError, match="checksum/source metadata differs"):
        lock_metadata(tmp_path, bad)
