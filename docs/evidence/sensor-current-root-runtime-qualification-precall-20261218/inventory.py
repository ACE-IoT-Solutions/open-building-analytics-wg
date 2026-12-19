"""Source/Git/filesystem metadata only; imports no project or scientific modules."""

import ast
from collections import deque
from email.parser import BytesParser
import hashlib
import json
from pathlib import Path
import posixpath
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = Path("/tmp/oba-native-profiles-sql-portal-integration-20261216")
REVISION = "02363a43d"
SOURCE = Path("/tmp/oba-openfdd-sensor-reference-first-20261217")
PROVIDER = Path("/tmp/oba-econ-final-installed-python-20261215/venv/lib/python3.13/site-packages")
PROTOTYPE = Path("/tmp/oba-sensor-native-source-runtime-prototype-first-20261218")
OPTIONAL = ("pytz", "pyarrow", "bottleneck", "numexpr", "numba")


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


class Git:
    def __init__(self):
        self.head = subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", REVISION], text=True
        ).strip()
        raw = subprocess.check_output(
            ["git", "-C", str(ROOT), "ls-tree", "-rz", "--full-tree", self.head]
        )
        self.entries = {}
        for entry in raw.split(b"\0"):
            if entry:
                header, name = entry.split(b"\t", 1)
                mode, kind, oid = header.decode().split()
                assert kind == "blob"
                self.entries[name.decode()] = {"gitMode": mode, "gitObject": oid}
        self.process = subprocess.Popen(
            ["git", "-C", str(ROOT), "cat-file", "--batch"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )
        self.cache = {}

    def read(self, name, seen=()):
        assert name not in seen
        entry = self.entries[name]
        oid = entry["gitObject"]
        if oid not in self.cache:
            self.process.stdin.write((oid + "\n").encode())
            self.process.stdin.flush()
            header = self.process.stdout.readline().decode().split()
            assert header[:2] == [oid, "blob"]
            body = self.process.stdout.read(int(header[2]))
            assert self.process.stdout.read(1) == b"\n"
            self.cache[oid] = body
        body = self.cache[oid]
        if entry["gitMode"] == "120000":
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), body.decode()))
            assert target in self.entries and not target.startswith("../")
            resolved, raw = self.read(target, (*seen, name))
            return resolved, raw
        assert entry["gitMode"] in {"100644", "100755"}
        return name, body

    def close(self):
        self.process.stdin.close()
        assert self.process.wait() == 0


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from strings(item)


def optional(roots):
    result = {}
    for wanted in OPTIONAL:
        modules, metadata = [], []
        for root in roots:
            candidates = [root / wanted / "__init__.py", root / (wanted + ".py")]
            candidates += list(root.glob(wanted + ".*.so"))
            for path in candidates:
                if path.is_file():
                    modules.append({"path": str(path), **pin(path)})
            for directory in root.glob("*.dist-info"):
                path = directory / "METADATA"
                if path.is_file():
                    message = BytesParser().parsebytes(path.read_bytes())
                    if message["Name"].lower().replace("_", "-") == wanted:
                        metadata.append(
                            {
                                "path": str(path),
                                "name": message["Name"],
                                "version": message["Version"],
                                **pin(path),
                            }
                        )
        result[wanted] = {
            "modulePresent": bool(modules),
            "metadataPresent": bool(metadata),
            "modules": modules,
            "metadata": metadata,
        }
    return result


def main():
    generated = HERE / "_generated"
    generated.mkdir(exist_ok=True)
    git = Git()
    selected = {
        name
        for name in git.entries
        if name.startswith(("packages/python/", "spec/", "rules/", "scripts/"))
    }
    selected.update(
        name
        for name in git.entries
        if name.startswith("conformance/")
        and not name.startswith(
            ("conformance/results/", "conformance/profile-results/", "conformance/diagnostics/")
        )
    )
    selected.update(
        name for name in ["pyproject.toml", "uv.lock", "LICENSE"] if name in git.entries
    )
    roots = [
        "docs/unitary-native/_generated/szvav-hand-v2",
        "docs/evidence/vpacc-rich-hand-contracts/_generated",
        "docs/evidence/vpacc-rich-supplement/_generated",
        "docs/evidence/openfdd-schedule-runtime-source-contract-20261215/pg17-qualification",
    ]
    selected.update(
        name for name in git.entries if any(name.startswith(prefix + "/") for prefix in roots)
    )
    current = "docs/evidence/szvav-native-hand-authority-20261216/CURRENT.json"
    _, raw_current = git.read(current)
    freeze = json.loads(raw_current)["freezePath"]
    selected.update({current, freeze})
    parsed_doc_inputs = {
        current,
        freeze,
        "docs/unitary-native/_generated/szvav-hand-v2/source-pins.json",
    }
    queue = deque(sorted(selected))
    read = set()
    while queue:
        name = queue.popleft()
        if name in read:
            continue
        read.add(name)
        _, raw = git.read(name)
        refs = []
        if name.endswith((".json", "card.yaml")) and (
            not name.startswith("docs/") or name in parsed_doc_inputs
        ):
            try:
                refs = list(strings(json.loads(raw)))
            except (UnicodeDecodeError, ValueError):
                pass
        elif name.endswith(".py") and (
            name.startswith("conformance/") or name == "packages/python/hatch_build.py"
        ):
            refs = [
                node.value
                for node in ast.walk(ast.parse(raw))
                if isinstance(node, ast.Constant) and isinstance(node.value, str)
            ]
        for ref in refs:
            if ref in git.entries:
                matches = [ref]
            elif (
                ref.startswith(("docs/", "packages/"))
                and ref.count("/") >= 2
                and not any(c in ref for c in "\n{}*")
            ):
                matches = [path for path in git.entries if path.startswith(ref.rstrip("/") + "/")]
            else:
                matches = []
            for match in matches:
                if match not in selected:
                    selected.add(match)
                    queue.append(match)
    manifest = {}
    for name in sorted(selected):
        resolved, raw = git.read(name)
        manifest[name] = {
            **git.entries[name],
            "resolvedGitPath": resolved,
            "mode": int(git.entries[resolved]["gitMode"][-3:], 8),
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    (generated / "source-files.json").write_text(json.dumps(manifest, indent=2) + "\n")
    contexts = {
        "qualifiedOriginalSourceProcess": [
            SOURCE / "source-closure-corrected1",
            SOURCE / "dependencies",
        ],
        "originalInstalledProviderOnlyNotQualifiedSysPath": [PROVIDER],
        "proposedSource4Native15Payload": [PROTOTYPE / "dependencies"],
    }
    presence = {
        name: {"roots": list(map(str, roots)), "presence": optional(roots)}
        for name, roots in contexts.items()
    }
    (generated / "optional-presence.json").write_text(json.dumps(presence, indent=2) + "\n")
    reports = {}
    for name, count in [
        ("conformance/results/python.json", 3405),
        ("conformance/profile-results/szvav-python.json", 253),
        ("conformance/profile-results/oa1-python.json", 101),
        ("conformance/profile-results/chw1-python.json", 66),
        ("conformance/profile-results/cw3-python.json", 21),
    ]:
        _, raw = git.read(name)
        report = json.loads(raw)
        keys = [{"ruleId": row["ruleId"], "caseId": row["caseId"]} for row in report["results"]]
        assert len(keys) == count and len({(row["ruleId"], row["caseId"]) for row in keys}) == count
        assert all(row["pass"] for row in report["results"])
        reports[name] = {
            "sourceReportSha256": hashlib.sha256(raw).hexdigest(),
            "corpusDigest": report["corpusDigest"],
            "membership": keys,
            "count": count,
            "rules": len({row["ruleId"] for row in keys}),
            "basis": "Prior current-source report membership only; not new execution credit",
        }
    assert reports["conformance/results/python.json"]["rules"] == 97
    git.close()
    (generated / "expected-membership.json").write_text(json.dumps(reports, indent=2) + "\n")
    receipt = {
        "scope": "SOURCE_GIT_AND_FILESYSTEM_METADATA_ONLY",
        "rootHead": git.head,
        "sourceFiles": len(manifest),
        "sourceBytes": sum(row["bytes"] for row in manifest.values()),
        "closure": pin(generated / "source-files.json"),
        "optionalPresence": pin(generated / "optional-presence.json"),
        "buildInstallImportOrEvaluationExecuted": False,
    }
    (generated / "inventory-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
