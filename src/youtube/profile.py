from __future__ import annotations

from typing import Any

from .client import YouTubeClient


class Profile:

    def __init__(self, client: YouTubeClient):
        self.client = client

    def get(self) -> dict[str, Any]:
        return self.client.get_profile()