import pytest

from backend.services.page_cleaner import PageCleaner
from src.models import FetchedPage


def test_cleaner_removes_page_chrome_and_normalizes_text() -> None:
    page = FetchedPage(
        url="https://example.com/article",
        status_code=200,
        content_type="text/html",
        html="""
        <html><head><title>  Useful Article </title><script>ignore()</script></head>
        <body><nav>Menu</nav><main><h1>Heading</h1><p>Useful   article text.</p></main><footer>Footer</footer></body></html>
        """,
    )

    cleaned = PageCleaner().clean(page)

    assert cleaned.title == "Useful Article"
    assert cleaned.text == "Heading Useful article text."
    assert "Menu" not in cleaned.text
    assert "Footer" not in cleaned.text


def test_cleaner_rejects_non_html_content() -> None:
    page = FetchedPage("https://example.com/file.pdf", 200, "application/pdf", "binary")

    with pytest.raises(ValueError, match="PDF page did not include readable bytes"):
        PageCleaner().clean(page)
