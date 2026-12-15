"""Trust-boundary tests independent of numerical rule kernels."""

from pathlib import Path
import tarfile

import pytest

from scripts.release import metadata, native
from scripts.release.common import archive, run, sha, write
from scripts.release.verify import verify


def checksums(directory: Path):
    files = sorted(p for p in directory.iterdir() if p.name != "SHA256SUMS")
    (directory / "SHA256SUMS").write_text("".join(f"{sha(p)}  {p.name}\n" for p in files))


def complete(directory: Path):
    directory.mkdir()
    write(
        directory / "release.json",
        {"dryRun": True, "publicationPerformed": False, "corpusDigest": "current"},
    )
    write(directory / "conformance.json", {"corpusDigest": "current"})
    for language in ("python", "rust", "r", "axon", "sql", "cdl"):
        artifact = directory / (language + ".artifact")
        artifact.write_text("native artifact " + language)
        write(
            directory / f"{language}-verification.json",
            {"nativeArtifactChecksPassed": True, "artifacts": {artifact.name: sha(artifact)}},
        )
    checksums(directory)


@pytest.mark.parametrize("mutation", ["missing", "changed", "extra"])
def test_download_rejects_corruption(tmp_path, mutation):
    directory = tmp_path / "release"
    complete(directory)
    verify(directory)
    if mutation == "missing":
        (directory / "r.artifact").unlink()
    elif mutation == "changed":
        (directory / "python.artifact").write_text("changed")
    else:
        (directory / "unlisted").write_text("extra")
    with pytest.raises(ValueError, match="Missing, extra or modified"):
        verify(directory)


def test_checksums_do_not_override_installed_receipt(tmp_path):
    directory = tmp_path / "release"
    complete(directory)
    (directory / "sql.artifact").write_text("different program")
    checksums(directory)
    with pytest.raises(ValueError, match="native receipt differ"):
        verify(directory)


def test_rejects_stale_corpus(tmp_path, monkeypatch):
    (tmp_path / "web/public").mkdir(parents=True)
    write(tmp_path / "web/public/conformance.json", {"corpusDigest": "old"})
    monkeypatch.setattr(metadata, "corpus_digest", lambda root, language=None: "new")
    with pytest.raises(ValueError, match="Stale release matrix"):
        metadata.snapshot(tmp_path)


def test_reproducible_archive_excludes_unlisted_file(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "source.sql").write_text("SELECT 1")
    (source / "untracked-secret").write_text("never archive")
    a, b = tmp_path / "a.tar.gz", tmp_path / "b.tar.gz"
    archive(source, [source / "source.sql"], a, "package")
    archive(source, [source / "source.sql"], b, "package")
    assert sha(a) == sha(b)
    with tarfile.open(a) as package:
        assert package.getnames() == ["package/source.sql"]


def test_reuse_rejects_omitted_new_source(tmp_path, monkeypatch):
    import shutil

    root = tmp_path / "packages/rust/crates/oba-rules"
    (root / "src").mkdir(parents=True)
    (root / "Cargo.toml").write_text(
        '[package]\nname="oba-rules"\nversion="1.2.3"\ninclude=["src/**"]\n'
    )
    (root / "src/lib.rs").write_text("pub fn original() {}")
    (tmp_path / "Cargo.toml").write_text('[workspace.package]\nversion="1.2.3"\n')
    (tmp_path / "Cargo.lock").write_text(
        'version=4\n[[package]]\nname="oba-rules"\nversion="1.2.3"\n'
    )
    stage = tmp_path / "stage"
    shutil.copytree(root, stage)
    shutil.copy2(root / "Cargo.toml", stage / "Cargo.toml.orig")
    (stage / "Cargo.toml").write_text(
        (stage / "Cargo.toml").read_text() + '[lib]\nname="oba_rules"\npath="src/lib.rs"\n'
    )
    shutil.copy2(tmp_path / "Cargo.lock", stage / "Cargo.lock")
    artifact = tmp_path / "oba-rules-1.2.3.crate"
    archive(stage, [p for p in stage.rglob("*") if p.is_file()], artifact, "oba-rules-1.2.3")
    monkeypatch.setattr(native, "ROOT", tmp_path)
    native.crate_sources(artifact, "oba-rules")
    (root / "src/new.rs").write_text("new implementation")
    with pytest.raises(ValueError, match="Missing packaged source"):
        native.crate_sources(artifact, "oba-rules")


def test_preserves_first_failure_log(tmp_path):
    with pytest.raises(Exception):
        run(["false"], tmp_path, tmp_path / "logs", "first")
    original = (tmp_path / "logs/first.log").read_bytes()
    with pytest.raises(FileExistsError):
        run(["true"], tmp_path, tmp_path / "logs", "first")
    assert (tmp_path / "logs/first.log").read_bytes() == original
