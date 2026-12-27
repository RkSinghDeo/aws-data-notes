"""Rebuild the note index in README.md.

Each note is a markdown file in a topic folder with a `date:` line in its
front matter and a `# title` line. The index lists folders in a fixed order
and notes newest first inside each folder.

    python scripts/build_index.py          # rewrite README.md
    python scripts/build_index.py --check  # exit 1 if README.md is stale (CI)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS = [
    "glue", "redshift", "iceberg", "athena", "airflow", "kinesis",
    "lambda", "cdk", "bedrock", "dbt", "finops",
]
START = "<!-- index:start -->"
END = "<!-- index:end -->"

DATE_RE = re.compile(r"^date:\s*(\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)
TITLE_RE = re.compile(r"^# (.+)$", re.MULTILINE)


def read_note(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    date = DATE_RE.search(text)
    title = TITLE_RE.search(text)
    if not date or not title:
        raise ValueError(f"{path} needs a 'date:' line and a '# title' line")
    return date.group(1), title.group(1).strip()


def render(root: Path = ROOT) -> str:
    lines = []
    for topic in TOPICS:
        folder = root / topic
        if not folder.is_dir():
            continue
        notes = [(*read_note(p), p) for p in folder.glob("*.md")]
        if not notes:
            continue
        # newest first, then by file name so the order is stable
        notes.sort(key=lambda n: (n[0], n[2].name), reverse=True)
        lines.append(f"### {topic}\n")
        for date, title, path in notes:
            lines.append(f"- [{title}]({topic}/{path.name}) ({date})")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def update(readme: str, index: str) -> str:
    if START not in readme or END not in readme:
        raise ValueError("README.md is missing the index markers")
    head, rest = readme.split(START, 1)
    _, tail = rest.split(END, 1)
    return f"{head}{START}\n{index}{END}{tail}"


def main(argv: list[str]) -> int:
    readme_path = ROOT / "README.md"
    current = readme_path.read_text(encoding="utf-8")
    wanted = update(current, render())
    if "--check" in argv:
        if current != wanted:
            print("README.md index is stale, run: python scripts/build_index.py")
            return 1
        print("README.md index is current")
        return 0
    readme_path.write_text(wanted, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
