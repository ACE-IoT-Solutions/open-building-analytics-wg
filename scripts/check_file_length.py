"""Enforce the authored-source limit; preserve historical evidence without rewriting it."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {
    ".git",
    ".venv",
    "node_modules",
    "target",
    "dist",
    "__pycache__",
    ".claude-flow",
    ".hive-mind",
    ".pytest_cache",
    ".ruff_cache",
}
SUFFIXES = {
    ".py",
    ".rs",
    ".ts",
    ".vue",
    ".scss",
    ".md",
    ".yaml",
    ".yml",
    ".toml",
    ".sql",
    ".R",
    ".axon",
    ".fan",
    ".mo",
    ".xeto",
    ".js",
    ".mjs",
    ".sh",
    ".json",
}


def main() -> int:
    failures = []
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        if any(part in EXCLUDED for part in relative.parts):
            continue
        # Historical documents are retained verbatim, not newly authored material.
        if relative.parts[:2] == ("docs", "legacy") or "_generated" in relative.parts:
            continue
        # Dependency locks, reports, generated portal bundles and pinned upstream sources are
        # machine generated or preserved verbatim; handwritten cards/schemas remain checked.
        if (
            path.name == "package-lock.json"
            or "generated" in relative.parts
            # Public matrix is the generated mirror of conformance/build_matrix.py reports.
            or relative.as_posix() == "web/public/conformance.json"
            or relative.parts[:2] in {("conformance", "results"), ("conformance", "diagnostics")}
            or relative.parts[:3] == ("spec", "roles", "upstream")
            or relative.parts[:2] == ("spec", "ontologies")
            or relative.parts[:2] == ("web", "pkg")
            or relative.parts[:2] in {("web", "test-results"), ("web", "playwright-report")}
        ):
            continue
        if path.is_file() and path.suffix in SUFFIXES:
            count = len(path.read_text().splitlines())
            if count > 500:
                failures.append(f"{relative}: {count} lines (maximum 500)")
    print("\n".join(failures) if failures else "Authored files satisfy the 500-line limit.")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
