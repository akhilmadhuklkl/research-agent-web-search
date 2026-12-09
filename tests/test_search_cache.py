from backend.services.search_cache import CachedSearchClient
from src.models import Source


class FakeSearchClient:
    def __init__(self) -> None:
        self.calls = 0

    def search(self, query: str, max_results: int | None = None) -> list[Source]:
        self.calls += 1
        return [Source(query, "https://example.test", query)]


def test_cache_reuses_results_and_returns_a_copy() -> None:
    client = FakeSearchClient()
    cached = CachedSearchClient(client)
    first = cached.search("same query", 3)
    first.clear()
    second = cached.search("same query", 3)
    assert client.calls == 1
    assert len(second) == 1


def test_cache_evicts_oldest_entry() -> None:
    client = FakeSearchClient()
    cached = CachedSearchClient(client, max_entries=1)
    cached.search("first")
    cached.search("second")
    cached.search("first")
    assert client.calls == 3
