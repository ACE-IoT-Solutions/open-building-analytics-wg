"""Fixed installed-package resource ownership; no caller scientific domain policy."""

from pathlib import Path
import ast
import hashlib
import json

ANCHOR = Path(__file__).absolute().parents[1]


def sha(body):
    return hashlib.sha256(body).hexdigest()


def owned(path, *, directory):
    path = Path(path).absolute()
    if ".." in path.parts or ".." in ANCHOR.parts or ANCHOR.is_symlink() or not ANCHOR.is_dir():
        raise ValueError("Owned package anchor differs")
    relative = path.relative_to(ANCHOR)
    current = ANCHOR
    for position, part in enumerate(relative.parts):
        current = current / part
        if current.is_symlink():
            raise ValueError("Owned component is an alias")
        is_directory = position < len(relative.parts) - 1 or directory
        if is_directory and not current.is_dir() or not is_directory and not current.is_file():
            raise ValueError("Owned component kind/membership differs")
    if not path.resolve().is_relative_to(ANCHOR.resolve()):
        raise ValueError("Owned resource escaped package anchor")
    return path


def resource(root, relative):
    root = owned(root, directory=True)
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Invalid owned relative path")
    return owned(root / path, directory=False).read_bytes()


def parse(body):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate metadata key")
            result[key] = value
        return result

    def constant(value):
        raise ValueError("Nonstandard metadata constant")

    value = json.loads(
        body.decode("utf-8", errors="strict"), object_pairs_hook=pairs, parse_constant=constant
    )
    if type(value) is not dict:
        raise ValueError("Owned metadata object required")
    return value


def cache(path):
    return "__pycache__" in path.parts or path.suffix in (".pyc", ".pyo")


def compiled_hash(module):
    """Read the current generated literal without importing or executing metadata."""
    body = resource(module, "_compiled.py")
    try:
        tree = ast.parse(body.decode("utf-8", errors="strict"))
    except (SyntaxError, UnicodeError) as error:
        raise ValueError("Malformed compiled metadata") from error
    if len(tree.body) != 2:
        raise ValueError("Compiled metadata shape differs")
    doc, declaration = tree.body
    if not (
        isinstance(doc, ast.Expr)
        and isinstance(doc.value, ast.Constant)
        and type(doc.value.value) is str
        and isinstance(declaration, ast.Assign)
        and len(declaration.targets) == 1
        and isinstance(declaration.targets[0], ast.Name)
        and declaration.targets[0].id == "CONTRACT_SHA"
        and isinstance(declaration.value, ast.Constant)
    ):
        raise ValueError("Compiled metadata declaration differs")
    value = declaration.value.value
    if value is not None and not (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    ):
        raise ValueError("Compiled contract hash literal differs")
    return value


def file_members(module):
    """Reject every owned alias before excluding ordinary compiled-cache files."""
    result = set()
    for path in module.rglob("*"):
        if path.is_symlink():
            raise ValueError("Owned module/resource component is an alias")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError("Owned module/resource component kind differs")
        if not cache(path):
            result.add(str(path.relative_to(module)))
    return result
