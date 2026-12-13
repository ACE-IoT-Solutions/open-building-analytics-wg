"""Check all maintained Python explicitly, including editable workspace package sources.

Pyrefly treats editable-install source roots as site-packages and excludes them in project mode.
Explicit file arguments prevent that exclusion. Historical legacy code is a frozen compatibility
surface; its regression suite is blocking, while all new Python is type checked here.
"""

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    paths: list[str] = []
    for folder in (
        "packages/python/src/open_building_analytics",
        "packages/sql/harness",
        "packages/sql/tests",
        "scripts",
        "conformance",
    ):
        for path in (ROOT / folder).rglob("*.py"):
            if "legacy" not in path.relative_to(ROOT).parts:
                paths.append(str(path.relative_to(ROOT)))
    return subprocess.run(["uv", "run", "pyrefly", "check", *sorted(paths)], cwd=ROOT).returncode


if __name__ == "__main__":
    raise SystemExit(main())
