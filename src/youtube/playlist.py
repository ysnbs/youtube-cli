from __future__ import annotations

from typing import Any

from .client import YouTubeClient


class Playlist:

    def __init__(self, client: YouTubeClient):
        self.client = client

    def list(self) -> dict[str, Any]:
        return self.client.list_playlists()

    def create(self, title: str) -> dict[str, Any]:
        title = title.strip()
        if not title:
            raise ValueError("playlist title cannot be empty")
        return self.client.create_playlist(title)

    def show(self, playlist_id: str) -> dict[str, Any]:
        self._require_id(playlist_id, "playlist_id")
        return self.client.list_playlist_items(playlist_id)

    def edit(self, playlist_id: str, title: str) -> dict[str, Any]:
        self._require_id(playlist_id, "playlist_id")
        title = title.strip()
        if not title:
            raise ValueError("playlist title cannot be empty")
        return self.client.update_playlist(playlist_id, title)

    def delete(self, playlist_id: str) -> dict[str, Any]:
        self._require_id(playlist_id, "playlist_id")
        return self.client.delete_playlist(playlist_id)

    def add(self, playlist_id: str, video_id: str) -> dict[str, Any]:
        self._require_id(playlist_id, "playlist_id")
        self._require_id(video_id, "video_id")
        return self.client.add_to_playlist(playlist_id, video_id)

    def remove(self, playlist_item_id: str) -> dict[str, Any]:
        self._require_id(playlist_item_id, "playlist_item_id")
        return self.client.remove_from_playlist(playlist_item_id)

    @staticmethod
    def _require_id(value: str, name: str) -> None:
        if not value.strip():
            raise ValueError(f"{name} cannot be empty")