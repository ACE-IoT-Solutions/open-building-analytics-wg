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
    paths.extend(["packages/python/hatch_build.py", "packages/python/terminal_setback_bundle.py"])
    for folder in (
        "packages/python/src/open_building_analytics",
        "packages/sql/harness",
        "packages/sql/tests",
        "packages/sql/openfdd_profile",
        "packages/axon",
        "packages/cdl",
        "scripts",
        "conformance",
    ):
        for path in (ROOT / folder).rglob("*.py"):
            relative = path.relative_to(ROOT)
            if relative.is_relative_to("packages/axon/build") or any(
                relative.is_relative_to(f"packages/cdl/{folder}") for folder in ["build", "target"]
            ):
                continue
            # Preserve the audited upstream renderer/SQL bundle verbatim; check OBA transport.
            if relative.is_relative_to("packages/sql/openfdd_profile/upstream"):
                continue
            # Exact owned zone resource mirror: archived sources/actors are byte-pinned
            # evidence, not maintained Python. Active zone modules remain checked.
            if relative.is_relative_to(
                "packages/python/src/open_building_analytics/zone_comfort/bundle"
            ):
                continue
            # Exact owned terminal-setback bundle mirrors source/evidence verbatim.
            # Active19 native modules,4 conformance modules and build helper stay checked.
            if relative.is_relative_to(
                "packages/python/src/open_building_analytics/terminal_setback/bundle"
            ):
                continue
            if "legacy" not in relative.parts:
                paths.append(str(path.relative_to(ROOT)))
    return subprocess.run(["uv", "run", "pyrefly", "check", *sorted(paths)], cwd=ROOT).returncode


if __name__ == "__main__":
    raise SystemExit(main())
