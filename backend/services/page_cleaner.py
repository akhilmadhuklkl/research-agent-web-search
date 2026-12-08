"""Extract readable article text from fetched HTML."""

import re

from bs4 import BeautifulSoup

from src.models import CleanedPage, FetchedPage


class PageCleaner:
    """Remove common page chrome and normalize the remaining text."""

    REMOVED_TAGS = ("script", "style", "title", "nav", "footer", "header", "aside", "form", "noscript")

    def clean(self, page: FetchedPage) -> CleanedPage:
        """Return readable text while preserving the fetched page URL."""
        if page.content_type and page.content_type not in {"text/html", "application/xhtml+xml"}:
            raise ValueError(f"Unsupported page content type: {page.content_type}")

        soup = BeautifulSoup(page.html, "html.parser")
        for tag_name in self.REMOVED_TAGS:
            for tag in soup.find_all(tag_name):
                tag.decompose()

        title = soup.title.get_text(" ", strip=True) if soup.title else "Untitled page"
        text = soup.get_text(" ", strip=True)
        text = re.sub(r"\s+", " ", text).strip()
        return CleanedPage(url=page.url, title=title or "Untitled page", text=text)
