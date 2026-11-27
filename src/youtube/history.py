from __future__ import annotations

from typing import Any

from .client import YouTubeClient


class History:

    def __init__(self, client: YouTubeClient):
        self.client = client

    def list(self, max_results: int = 10) -> dict[str, Any]:
        if not 1 <= max_results <= 50:
            raise ValueError("max_results must be between 1 and 50")

        return self.client.get_history(max_results)