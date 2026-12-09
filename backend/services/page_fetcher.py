"""Retrieve web pages for later content cleaning."""

import ipaddress
import socket
from typing import Any
from urllib.parse import urlsplit

import requests

from src.config import Settings, get_settings
from src.models import FetchedPage


class PageFetcher:
    """Download HTML pages with bounded, testable HTTP behavior."""

    def __init__(self, settings: Settings | None = None, session: Any | None = None):
        self.settings = settings or get_settings()
        self.session = session or requests.Session()

    def fetch(self, url: str) -> FetchedPage:
        """Fetch one page and retain a bounded amount of HTML."""
        if not url.strip():
            raise ValueError("Page URL cannot be empty")
        safe_url = validate_public_url(url)

        response = self.session.get(
            safe_url,
            headers={"User-Agent": "ResearchAgent/0.1 (+local development)"},
            timeout=20,
        )
        response.raise_for_status()
        content_type = response.headers.get("content-type", "").split(";", 1)[0].strip()
        return FetchedPage(
            url=safe_url,
            status_code=response.status_code,
            content_type=content_type,
            html=response.text[: self.settings.max_page_chars],
            content=getattr(response, "content", response.text.encode("utf-8"))[: self.settings.max_page_chars],
        )


def validate_public_url(url: str) -> str:
    """Reject non-web and private-network URLs to reduce SSRF risk."""
    candidate = url.strip()
    parts = urlsplit(candidate)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("Page URL must use HTTP or HTTPS")
    if parts.username or parts.password:
        raise ValueError("Page URL cannot contain embedded credentials")
    addresses = {info[4][0] for info in socket.getaddrinfo(parts.hostname, None)}
    for address in addresses:
        ip = ipaddress.ip_address(address)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise ValueError("Page URL resolves to a private or reserved network address")
    return candidate
