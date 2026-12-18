"""Maintained portability subprocesses inherit exact source artifact configuration."""

from pathlib import Path

from packages.sql.harness.run import argument_parser

NAMES = (
    "OBA_SOURCE_SQL_PYTHON",
    "OBA_SOURCE_SQL_PROJECTION",
    "OBA_SOURCE_SQL_PROJECTION_SHA256",
)


def test_absent_source_environment_keeps_explicit_configuration_optional(monkeypatch):
    for name in NAMES:
        monkeypatch.delenv(name, raising=False)
    args = argument_parser().parse_args([])
    assert (args.source_python, args.source_projection, args.source_projection_sha256) == (
        None,
        None,
        None,
    )


def test_source_environment_is_inherited_and_projection_has_path_type(monkeypatch):
    monkeypatch.setenv(NAMES[0], "/owned/install/bin/python")
    monkeypatch.setenv(NAMES[1], "/owned/source context/projection.json")
    monkeypatch.setenv(NAMES[2], "1" * 64)
    args = argument_parser().parse_args([])
    assert args.source_python == "/owned/install/bin/python"
    assert args.source_projection == Path("/owned/source context/projection.json")
    assert args.source_projection_sha256 == "1" * 64


def test_explicit_source_flags_override_environment(monkeypatch):
    for name in NAMES:
        monkeypatch.setenv(name, "environment-value")
    args = argument_parser().parse_args(
        [
            "--source-python",
            "/explicit/python",
            "--source-projection",
            "/explicit/projection.json",
            "--source-projection-sha256",
            "2" * 64,
        ]
    )
    assert args.source_python == "/explicit/python"
    assert args.source_projection == Path("/explicit/projection.json")
    assert args.source_projection_sha256 == "2" * 64
