# youtube/interactions.py

from .client import YouTubeClient


class YouTubeInteractions:

    def __init__(self, client: YouTubeClient):
        self.client = client

    def like(self, video_id: str):
        return self.client.rate_video(
            video_id,
            "like",
        )

    def dislike(self, video_id: str):
        return self.client.rate_video(
            video_id,
            "dislike",
        )

    def remove_rating(self, video_id: str):
        return self.client.rate_video(
            video_id,
            "none",
        )

    def comment(self, video_id: str, text: str):
        return self.client.comment_video(
            video_id,
            text,
        )