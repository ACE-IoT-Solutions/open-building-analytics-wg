"""The real CLI bridge must keep file arguments valid after changing child cwd."""

import json
from pathlib import Path
import subprocess

import pytest

from packages.sql.harness import source_native


@pytest.mark.parametrize("backend", ["duckdb", "postgres"])
@pytest.mark.parametrize("rule", ["openfdd.econ-1", "openfdd.sched-1"])
def test_relative_output_keeps_request_and_diagnostics_absolute(
    tmp_path, monkeypatch, backend, rule
):
    monkeypatch.chdir(tmp_path)
    raw_request = b'{"number":1e309,"negativeZero":-0.0}\n'
    output = Path("observations with spaces") / "first case"
    observed = []

    def child(command, *, cwd, capture_output, check):
        assert capture_output and not check
        assert cwd == output.resolve()
        assert Path(cwd).is_absolute()
        option = "--request" if rule == "openfdd.sched-1" else "--input"
        request = Path(command[command.index(option) + 1])
        diagnostics = Path(command[command.index("--diagnostics-out") + 1])
        assert request == cwd / "request.json"
        assert diagnostics == cwd / "raw-fetch.jsonl"
        assert request.is_absolute() and diagnostics.is_absolute()
        assert request.read_bytes() == raw_request
        assert ("--dsn" in command) == (backend == "postgres")
        observed.append(command)
        return subprocess.CompletedProcess(command, 0, b'{"bridge":"ok"}\n', b"")

    monkeypatch.setattr(source_native.subprocess, "run", child)
    arguments = dict(
        python="owned-python",
        rule=rule,
        backend=backend,
        request_bytes=raw_request,
        directory=output,
        dsn="host=owned-socket" if backend == "postgres" else None,
    )
    assert source_native.run_case(**arguments) == {"bridge": "ok"}
    assert len(observed) == 1
    assert (output / "stdout").read_bytes() == b'{"bridge":"ok"}\n'
    assert json.loads((output / "exit.json").read_bytes()) == {"exit": 0}
    with pytest.raises(FileExistsError, match="existing native source case output"):
        source_native.run_case(**arguments)
    assert len(observed) == 1
