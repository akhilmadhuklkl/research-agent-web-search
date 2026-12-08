from pathlib import Path

from backend.services.report_store import MarkdownReportStore
from src.config import Settings


def test_store_saves_markdown_with_safe_filename(tmp_path: Path) -> None:
    settings = Settings(None, None, "test-model", 5, 6, 1000, tmp_path)
    path = MarkdownReportStore(settings).save("How does AI work? / now", "# Report\n")

    assert path.parent == tmp_path.resolve()
    assert path.suffix == ".md"
    assert path.name.startswith("how-does-ai-work-now-")
    assert path.read_text(encoding="utf-8") == "# Report\n"


def test_store_uses_default_settings_when_not_provided(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("REPORTS_DIR", str(tmp_path))
    path = MarkdownReportStore().save("", "content")
    assert path.parent == tmp_path.resolve()
