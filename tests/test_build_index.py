import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_index  # noqa: E402
import run_snippets  # noqa: E402


def note(folder: Path, name: str, date: str, title: str) -> None:
    folder.mkdir(exist_ok=True)
    (folder / name).write_text(f"---\ndate: {date}\n---\n\n# {title}\n\nbody\n")


def test_newest_first_inside_a_folder(tmp_path):
    note(tmp_path / "glue", "a.md", "2026-12-01", "older")
    note(tmp_path / "glue", "b.md", "2026-12-20", "newer")
    out = build_index.render(tmp_path)
    assert out.index("newer") < out.index("older")


def test_folders_follow_topic_order_and_skip_unknown(tmp_path):
    note(tmp_path / "redshift", "r.md", "2026-12-01", "r note")
    note(tmp_path / "glue", "g.md", "2026-12-01", "g note")
    note(tmp_path / "scratch", "s.md", "2026-12-01", "not a topic")
    out = build_index.render(tmp_path)
    assert out.index("### glue") < out.index("### redshift")
    assert "not a topic" not in out


def test_note_without_date_is_an_error(tmp_path):
    (tmp_path / "glue").mkdir()
    (tmp_path / "glue" / "x.md").write_text("# no date here\n")
    with pytest.raises(ValueError, match="date"):
        build_index.render(tmp_path)


def test_update_only_touches_text_between_markers():
    readme = f"intro\n{build_index.START}\nold\n{build_index.END}\nfooter\n"
    out = build_index.update(readme, "- new\n")
    assert out == f"intro\n{build_index.START}\n- new\n{build_index.END}\nfooter\n"


def test_update_without_markers_is_an_error():
    with pytest.raises(ValueError):
        build_index.update("no markers", "- x\n")


def test_checked_in_readme_is_current():
    assert build_index.main(["--check"]) == 0


def test_snippet_extraction_ignores_other_languages(tmp_path):
    path = tmp_path / "n.md"
    path.write_text("```sql\nselect 1\n```\n\n```python\nx = 1\n```\n")
    assert run_snippets.snippets(path) == ["x = 1\n"]
