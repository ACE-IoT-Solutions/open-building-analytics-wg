"""Local source/entry-point integrity for the CDL package, not toolchain attestation."""

import hashlib
import importlib.util
from pathlib import Path
from packages.cdl.transport import InputError

PACKAGE = Path(__file__).resolve().parent
SUFFIXES = {
    ".py",
    ".rs",
    ".sql",
    ".R",
    ".r",
    ".axon",
    ".fan",
    ".xeto",
    ".mo",
    ".cxf",
    ".toml",
    ".json",
    ".jsonld",
    ".lock",
}
EXCLUDED = {
    "target",
    "node_modules",
    "__pycache__",
    ".venv",
    "build",
    "dist",
    ".Rcheck",
    "pkg",
    "data",
}


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def runtime_sources(package):
    return {
        p.relative_to(package).as_posix(): file_sha(p)
        for p in package.rglob("*")
        if p.is_file()
        and p.suffix in SUFFIXES
        and not EXCLUDED.intersection(p.relative_to(package).parts)
    }


IMPORTED_SOURCES = runtime_sources(PACKAGE)


def digest(root):
    own_root = PACKAGE.parents[1]
    for relative in ["conformance/provenance.py", "conformance/results.schema.json"]:
        selected, own = root / relative, own_root / relative
        if not selected.is_file() or selected.read_bytes() != own.read_bytes():
            raise InputError(
                "invalid_root_helper",
                "/root/" + relative,
                "Selected evidence helper/schema differs from executing source",
            )
    current = runtime_sources(PACKAGE)
    if current != IMPORTED_SOURCES:
        raise InputError(
            "invalid_loaded_runtime",
            "/runtime",
            "Executing package changed after Python imported it; start a fresh process",
        )
    selected = runtime_sources(root / "packages/cdl")
    if selected != current:
        mismatch = next(
            k for k in sorted(set(selected) | set(current)) if selected.get(k) != current.get(k)
        )
        raise InputError(
            "invalid_root_runtime",
            "/root/packages/cdl/" + mismatch,
            "Selected and executing runtime file sets/bytes differ",
        )
    path = root / "conformance/provenance.py"
    spec = importlib.util.spec_from_file_location("cdl_provenance", path)
    if spec is None or spec.loader is None:
        raise InputError("invalid_root", "/root", "Provenance helper is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.corpus_digest(root, "cdl")


def entrypoint(entry, relative):
    actual, own = Path(entry).resolve(), PACKAGE / relative
    if not actual.is_file() or actual.read_bytes() != own.read_bytes():
        raise InputError(
            "invalid_entrypoint",
            "/entrypoint",
            "Executing CLI bytes differ from the imported package entry point",
        )
    return file_sha(actual)


def begin(root, entry, relative):
    return {"entry": entrypoint(entry, relative), "corpus": digest(root)}


def stable(root, entry, relative, before):
    try:
        after = begin(root, entry, relative)
    except InputError as failure:
        raise InputError(
            "source_changed",
            failure.record["path"],
            "Source, entry point or corpus changed during execution",
        ) from failure
    if after != before:
        raise InputError("source_changed", "/root", "Source/corpus changed during execution")
