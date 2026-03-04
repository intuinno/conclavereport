from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlparse

from conclavereport.models.report import SearchHit
from conclavereport.runtime.errors import SearchError

try:
    from duckduckgo_search import DDGS
except ImportError:  # pragma: no cover - optional dependency.
    DDGS = None


@dataclass(frozen=True)
class SearchConfig:
    per_query: int


class SearchClient:
    def __init__(self, config: SearchConfig) -> None:
        self._config = config

    def run_search(self, queries: list[str]) -> list[SearchHit]:
        hits: list[SearchHit] = []
        for query in queries:
            hits.extend(self._search_one(query))
        return self._dedupe_hits(hits)

    def _search_one(self, query: str) -> list[SearchHit]:
        disable_web = os.getenv("CONCLAVE_DISABLE_WEB_SEARCH", "0") == "1"
        if DDGS is None or disable_web:
            return self._fallback_hits(query)
        try:
            with DDGS() as ddgs:
                raw = list(ddgs.text(query, max_results=self._config.per_query))
        except Exception as exc:  # noqa: BLE001
            raise SearchError(f"search request failed for query '{query}'") from exc

        output: list[SearchHit] = []
        for item in raw:
            output.append(
                SearchHit(
                    query=query,
                    title=str(item.get("title", "")),
                    url=str(item.get("href", "")),
                    snippet=str(item.get("body", "")),
                )
            )
        return output

    def _fallback_hits(self, query: str) -> list[SearchHit]:
        slug = query.lower().replace(" ", "-")[:40]
        return [
            SearchHit(
                query=query,
                title=f"Deterministic source for {query}",
                url=f"https://example.com/research/{slug}",
                snippet=f"Synthetic evidence for query: {query}",
            )
        ]

    def _dedupe_hits(self, hits: list[SearchHit]) -> list[SearchHit]:
        seen: set[str] = set()
        deduped: list[SearchHit] = []
        for hit in hits:
            parsed = urlparse(hit.url)
            canonical = f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/")
            if canonical in seen:
                continue
            seen.add(canonical)
            deduped.append(hit)
        deduped.sort(key=lambda item: (item.query, item.url))
        return deduped
