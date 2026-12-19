"""Strict small owned metadata reader; no caller-dependent limits or scientific imports."""

import hashlib
import json
from pathlib import Path


def sha(body):
    return hashlib.sha256(body).hexdigest()


def parse(body):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate metadata key")
            result[key] = value
        return result

    def bad(_):
        raise ValueError("Nonstandard metadata constant")

    value = json.loads(
        body.decode("utf-8", errors="strict"), object_pairs_hook=pairs, parse_constant=bad
    )
    if type(value) is not dict:
        raise ValueError("Metadata object required")
    return value


ANCHOR = Path(__file__).absolute().parents[1]


def owned(path, *, directory):
    path = Path(path).absolute()
    if ".." in path.parts or ".." in ANCHOR.parts:
        raise ValueError("Owned paths must not contain parent navigation")
    if ANCHOR.is_symlink() or not ANCHOR.is_dir():
        raise ValueError("Owned package anchor is missing, aliased or not a directory")
    try:
        relative = path.relative_to(ANCHOR)
    except ValueError as error:
        raise ValueError("Owned path is outside fixed package anchor") from error
    current = ANCHOR
    for position, part in enumerate(relative.parts):
        current = current / part
        if current.is_symlink():
            raise ValueError("Owned component may not borrow a symlink")
        wants_directory = position < len(relative.parts) - 1 or directory
        if wants_directory and not current.is_dir():
            raise ValueError("Owned directory component is missing or has wrong kind")
        if not wants_directory and not current.is_file():
            raise ValueError("Owned file component is missing or has wrong kind")
    # External ancestry aliases are permitted only after checking each owned lexical node.
    if not path.resolve().is_relative_to(ANCHOR.resolve()):
        raise ValueError("Resolved owned resource escaped fixed installation anchor")
    return path


def resource(root, relative):
    root = owned(root, directory=True)
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Unsafe owned resource reference")
    return owned(root / path, directory=False).read_bytes()
