"""Run every ```python block in the notes, so a snippet that stops working
fails CI instead of sitting in a note.

Blocks run in a fresh namespace, one note at a time. SQL blocks are not run
here: notes that show warehouse SQL keep a python block next to it that runs
the same idea on DuckDB.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_index import TOPICS  # noqa: E402

BLOCK_RE = re.compile(r"^```python\n(.*?)^```", re.MULTILINE | re.DOTALL)


def snippets(path: Path) -> list[str]:
    return BLOCK_RE.findall(path.read_text(encoding="utf-8"))


def main() -> int:
    failed = 0
    ran = 0
    for topic in TOPICS:
        for path in sorted((ROOT / topic).glob("*.md")):
            for i, code in enumerate(snippets(path), 1):
                ran += 1
                try:
                    exec(compile(code, f"{path.relative_to(ROOT)}#{i}", "exec"), {})
                except Exception as exc:  # report every broken note, not just the first
                    failed += 1
                    print(f"FAIL {path.relative_to(ROOT)} block {i}: {exc!r}")
    print(f"{ran} snippets run, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
