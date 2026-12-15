"""Check local Markdown file links (HTTP links and fragment targets are out of scope)."""

from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    failures = []
    for folder in ("docs", "spec", "rules"):
        for path in (ROOT / folder).rglob("*.md"):
            if "legacy" in path.relative_to(ROOT).parts:
                continue
            for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", path.read_text()):
                target = target.split("#", 1)[0].strip("<>")
                if not target or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                    continue
                if not (path.parent / unquote(target)).exists():
                    failures.append(f"{path.relative_to(ROOT)}: missing {target}")
    print("\n".join(failures) if failures else "Relative Markdown links resolve.")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
