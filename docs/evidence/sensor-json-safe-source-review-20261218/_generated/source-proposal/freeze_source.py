"""Source/data-only checkpoint; never imports or calls a candidate/Source owner."""

from pathlib import Path
import gzip
import hashlib
import json
import subprocess

ROOT = Path(__file__).resolve().parents[4]
DOC = Path(__file__).resolve().parent
BASE = "92dc08c2edb10a759b5f9b1eb8791a0d265b9cf8"
PREFIX = "packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/"
CHANGED = [
    PREFIX + name + ".rs" for name in ("fingerprint", "fingerprint_safe", "mod", "parameters")
]


def pin(raw: bytes) -> dict:
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    ).stdout


def main() -> None:
    controls_path = DOC / "_generated/json-safe-controls.json"
    raw = controls_path.read_bytes()
    assert pin(raw)["sha256"] == "d4a93632f14d431dbbed0be7e79a83a8cfb1a6340abb39d0bcae957a67d4bf7f"
    controls = json.loads(raw)["controls"]
    old_raw = (DOC / "_generated/controls.json").read_bytes()
    assert (
        pin(old_raw)["sha256"] == "3209f71c3d222b67643a589d52e7b1d85703c25a280e985220906314ae28f114"
    )
    old = json.loads(old_raw)["controls"]
    assert len(controls) == 24 and len(old) == 18
    for before, after in zip(old, controls):
        for field in ("pairs", "keys", "paramsPairs"):
            assert before.get(field) == after.get(field), (before["id"], field)
    assert old[-1]["expected"] == controls[17]["expected"]
    # Existing registered Source escape classification is untouched.
    retained = []
    for name in ("source_escape.rs", "spike_runner.rs", "parameter_dict.rs"):
        path = PREFIX + name
        original = git("show", BASE + ":" + path)
        assert original == (ROOT / path).read_bytes()
        retained.append({"path": path, **pin(original)})
    actual = set(git("diff", "--name-only", BASE, "--", PREFIX).decode().splitlines())
    assert actual == set(CHANGED) - {PREFIX + "fingerprint_safe.rs"}, actual
    assert (ROOT / CHANGED[1]).is_file()
    rows = []
    for path in CHANGED:
        now = (ROOT / path).read_bytes()
        original = None if path.endswith("/fingerprint_safe.rs") else git("show", BASE + ":" + path)
        if original is not None:
            target = DOC / "_generated" / ("before-" + Path(path).name + ".gz")
            target.write_bytes(gzip.compress(original, mtime=0))
        rows.append(
            {
                "path": path,
                "before": pin(original) if original is not None else None,
                "after": pin(now),
                "authoredLines": len(now.splitlines()),
            }
        )
        assert len(now.splitlines()) < 500
    commands = [
        [
            "/opt/homebrew/opt/rustup/bin/rustfmt",
            "+1.85.0",
            "--edition",
            "2021",
            "--config",
            "skip_children=true",
            "--check",
            *[str(ROOT / p) for p in CHANGED if not p.endswith("/mod.rs")],
        ],
        [
            "/opt/homebrew/opt/rustup/bin/rustfmt",
            "+1.85.0",
            "--edition",
            "2021",
            "--config",
            "skip_children=true,reorder_modules=false",
            "--check",
            str(ROOT / (PREFIX + "mod.rs")),
        ],
        ["git", "diff", "--check"],
    ]
    quality = []
    for index, argv in enumerate(commands):
        result = subprocess.run(argv, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        log = DOC / "_generated/source-quality" / f"structured-{index}.json"
        value = {
            "argv": argv,
            "exit": result.returncode,
            "stdout": result.stdout.decode(),
            "stderr": result.stderr.decode(),
            "scope": "format/parse/whitespace only; no compiler/native calls",
        }
        log.write_text(json.dumps(value, indent=2) + "\n")
        quality.append({"path": str(log.relative_to(ROOT)), **pin(log.read_bytes())})
        assert result.returncode == 0, value
    receipt = {
        "scope": "SOURCE_ONLY_UNCOMPILED_JSON_SAFE_FINGERPRINT_SUCCESSOR",
        "dataOnlyFreezer": pin(Path(__file__).read_bytes()),
        "preservedScientificSource": BASE,
        "wrongPreprocessingControlsCommit": "42475859d",
        "correctedControlsBeforeSourceCommit": "f8a30e574",
        "controls": pin(raw),
        "controlCount": len(controls),
        "preservedPriorControlInputs": len(old),
        "sourceChanges": rows,
        "unchangedOwners": retained,
        "staticQuality": quality,
        "firstFormatObservation": "plain rustfmt mod check reported preexisting module reordering; no reordering applied. Structured mod parse/check explicitly preserves module order.",
        "scientificCalls": 0,
        "compilerCalls": 0,
        "sourceCalls": 0,
        "limits": [
            "No original98/124/public/changed-source execution claim.",
            "Original nonstandard JSON/NaN identity and wide-integer runtime formatting remain unresolved.",
        ],
    }
    output = DOC / "_generated/json-safe-source-checkpoint.json"
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(
        json.dumps(
            {
                "scope": receipt["scope"],
                "changedSourceFiles": len(rows),
                "controls": len(controls),
                "staticChecks": len(quality),
                **pin(output.read_bytes()),
            }
        )
    )


if __name__ == "__main__":
    main()
