"""Small process-local cache for repeated search queries."""

from collections import OrderedDict

from src.models import Source


class CachedSearchClient:
    """Cache successful search responses with a bounded least-recently-used store."""

    def __init__(self, client, max_entries: int = 128):
        if max_entries < 1:
            raise ValueError("max_entries must be greater than zero")
        self.client = client
        self.max_entries = max_entries
        self._cache: OrderedDict[str, list[Source]] = OrderedDict()

    def search(self, query: str, max_results: int | None = None) -> list[Source]:
        key = f"{query.strip()}::{max_results}"
        if key in self._cache:
            self._cache.move_to_end(key)
            return list(self._cache[key])
        results = self.client.search(query, max_results)
        self._cache[key] = list(results)
        self._cache.move_to_end(key)
        while len(self._cache) > self.max_entries:
            self._cache.popitem(last=False)
        return list(results)
