"""Extract readable article text from fetched HTML."""

import re

from bs4 import BeautifulSoup

from src.models import CleanedPage, FetchedPage


class PageCleaner:
    """Remove common page chrome and normalize the remaining text."""

    REMOVED_TAGS = ("script", "style", "title", "nav", "footer", "header", "aside", "form", "noscript")

    def clean(self, page: FetchedPage) -> CleanedPage:
        """Return readable text while preserving the fetched page URL."""
        if page.content_type == "application/pdf":
            return self._clean_pdf(page)
        if page.content_type and page.content_type not in {"text/html", "application/xhtml+xml"}:
            raise ValueError(f"Unsupported page content type: {page.content_type}")

        soup = BeautifulSoup(page.html, "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else "Untitled page"
        for tag_name in self.REMOVED_TAGS:
            for tag in soup.find_all(tag_name):
                tag.decompose()

        text = soup.get_text(" ", strip=True)
        text = re.sub(r"\s+", " ", text).strip()
        return CleanedPage(url=page.url, title=title or "Untitled page", text=text)

    @staticmethod
    def _clean_pdf(page: FetchedPage) -> CleanedPage:
        if not page.content:
            raise ValueError("PDF page did not include readable bytes")
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError("PDF support requires the pypdf package") from exc
        reader = PdfReader(page.content)
        text = "\n".join(
            f"[Page {index}]\n{pdf_page.extract_text() or ''}" for index, pdf_page in enumerate(reader.pages, start=1)
        ).strip()
        if not text:
            raise ValueError("PDF contained no readable text")
        return CleanedPage(url=page.url, title=page.url.rsplit("/", 1)[-1] or "PDF document", text=text)
