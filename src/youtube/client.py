# youtube/client.py

from __future__ import annotations

from typing import Any

from googleapiclient.discovery import Resource, build

from .auth import authenticate


class YouTubeClient:

    def __init__(self, service: Resource | None = None):
        self.youtube = service or build(
            "youtube",
            "v3",
            credentials=authenticate(),
        )

    def rate_video(
        self,
        video_id: str,
        rating: str,
    ) -> dict[str, Any]:
        return self.youtube.videos().rate(
            id=video_id,
            rating=rating,
        ).execute()

    def comment_video(
        self,
        video_id: str,
        text: str,
    ) -> dict[str, Any]:

        body = {
            "snippet": {
                "videoId": video_id,
                "topLevelComment": {
                    "snippet": {
                        "textOriginal": text,
                    }
                },
            }
        }

        return self.youtube.commentThreads().insert(
            part="snippet",
            body=body,
        ).execute()

    def search_videos(
        self,
        query: str,
        max_results: int = 10,
    ) -> dict[str, Any]:
        return self.youtube.search().list(
            part="snippet",
            q=query,
            type="video",
            maxResults=max_results,
        ).execute()

    def get_history(
        self,
        max_results: int = 10,
    ) -> dict[str, Any]:
        return self.youtube.activities().list(
            part="snippet,contentDetails",
            mine=True,
            maxResults=max_results,
        ).execute()

    def get_profile(self) -> dict[str, Any]:
        return self.youtube.channels().list(
            part="snippet,contentDetails,statistics",
            mine=True,
        ).execute()

    def list_playlists(
        self,
        max_results: int = 50,
    ) -> dict[str, Any]:
        return self.youtube.playlists().list(
            part="snippet,contentDetails",
            mine=True,
            maxResults=max_results,
        ).execute()

    def create_playlist(self, title: str) -> dict[str, Any]:
        return self.youtube.playlists().insert(
            part="snippet,status",
            body={
                "snippet": {"title": title},
                "status": {"privacyStatus": "private"},
            },
        ).execute()

    def get_playlist(self, playlist_id: str) -> dict[str, Any]:
        return self.youtube.playlists().list(
            part="snippet,contentDetails",
            id=playlist_id,
        ).execute()

    def update_playlist(
        self,
        playlist_id: str,
        title: str,
    ) -> dict[str, Any]:
        return self.youtube.playlists().update(
            part="snippet",
            body={
                "id": playlist_id,
                "snippet": {"title": title},
            },
        ).execute()

    def delete_playlist(self, playlist_id: str) -> dict[str, Any]:
        return self.youtube.playlists().delete(id=playlist_id).execute()

    def add_to_playlist(
        self,
        playlist_id: str,
        video_id: str,
    ) -> dict[str, Any]:
        return self.youtube.playlistItems().insert(
            part="snippet",
            body={
                "snippet": {
                    "playlistId": playlist_id,
                    "resourceId": {
                        "kind": "youtube#video",
                        "videoId": video_id,
                    },
                }
            },
        ).execute()

    def list_playlist_items(
        self,
        playlist_id: str,
        max_results: int = 50,
    ) -> dict[str, Any]:
        return self.youtube.playlistItems().list(
            part="snippet,contentDetails",
            playlistId=playlist_id,
            maxResults=max_results,
        ).execute()

    def remove_from_playlist(self, playlist_item_id: str) -> dict[str, Any]:
        return self.youtube.playlistItems().delete(
            id=playlist_item_id,
        ).execute()