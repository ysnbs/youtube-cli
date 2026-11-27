from __future__ import annotations

from typing import Any

from .client import YouTubeClient


class YouTubeSearch:

    def __init__(self, client: YouTubeClient):
        self.client = client

    def search(
        self,
        query: str,
        max_results: int = 10,
    ) -> dict[str, Any]:
        if not query.strip():
            raise ValueError("search query cannot be empty")
        if not 1 <= max_results <= 50:
            raise ValueError("max_results must be between 1 and 50")

        return self.client.search_videos(query, max_results)