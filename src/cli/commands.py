from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from .parser import Command

if TYPE_CHECKING:
    from ..play.player import Player
    from ..youtube.history import History
    from ..youtube.interaction import YouTubeInteractions
    from ..youtube.playlist import Playlist
    from ..youtube.profile import Profile
    from ..youtube.search import YouTubeSearch
    from .factory import Services

services: Services | None = None
_player: Player | None = None


def get_services() -> Services:
    global services
    if services is None:
        from .factory import Services

        services = Services()
    return services


def get_player() -> Player:
    """The player does not need YouTube authentication, so keep it separate."""
    global _player
    if _player is None:
        from ..play.player import Player

        _player = Player()
    return _player

def like(
    args: Sequence[str],
    interactions: YouTubeInteractions,
) -> None:
    if len(args) != 1:
        raise ValueError("usage: like <video_id>")

    video_id = args[0]

    interactions.like(video_id)

    print("Video liked.")


def comment(
    args: Sequence[str],
    interactions: YouTubeInteractions,
) -> None:
    if len(args) < 2:
        raise ValueError(
            "usage: comment <video_id> <text>"
        )

    video_id = args[0]
    text = " ".join(args[1:])

    interactions.comment(video_id, text)

    print("Comment published.")
def dislike(
    args: Sequence[str],
    interactions: YouTubeInteractions,) -> None:
    if len(args) != 1:
        raise ValueError("usage: dislike <video_id>")   
    video_id = args[0]
    interactions.dislike(video_id)
    print("Video disliked.")
def remove_rating(
    args: Sequence[str],
    interactions: YouTubeInteractions,) -> None:
    if len(args) != 1:
        raise ValueError("usage: remove_rating <video_id>")
    video_id = args[0]
    interactions.remove_rating(video_id)
    print("Rating removed.")
def share(args: Sequence[str]) -> None:
    if len(args) != 1:
        raise ValueError("usage: share <video_id>")

    video_id = args[0]

    if not video_id.strip():
        raise ValueError("video_id cannot be empty")

    print(
        f"https://www.youtube.com/watch?v={video_id}"
    )


def search(
    args: Sequence[str],
    search_service: YouTubeSearch,
) -> None:
    if not args:
        raise ValueError("usage: search <query>")

    results = search_service.search(" ".join(args))

    for index, item in enumerate(results.get("items", []), start=1):
        snippet = item.get("snippet", {})
        video_id = item.get("id", {}).get("videoId", "")
        title = snippet.get("title", "")
        print(f"{index}. title: {title} video_id: {video_id}")


def play(args: Sequence[str], player: Player) -> None:
    if len(args) != 1:
        raise ValueError("usage: play <video_id>")

    player.play(args[0])
    print("Video playback started.")


def stop(args: Sequence[str], player: Player) -> None:
    if args:
        raise ValueError("usage: stop")

    player.stop()
    print("Video playback stopped.")


def pause(args: Sequence[str], player: Player) -> None:
    if args:
        raise ValueError("usage: pause")

    player.pause()
    print("Video playback paused.")


def resume(args: Sequence[str], player: Player) -> None:
    if args:
        raise ValueError("usage: resume")

    player.resume()
    print("Video playback resumed.")


def history(args: Sequence[str], history_service: History) -> None:
    if args:
        raise ValueError("usage: history")

    results = history_service.list()
    for index, item in enumerate(results.get("items", []), start=1):
        snippet = item.get("snippet", {})
        title = snippet.get("title", "Untitled")
        event_type = snippet.get("type", "activity")
        print(f"{index}. {title} ({event_type})")


def profile(args: Sequence[str], profile_service: Profile) -> None:
    if args:
        raise ValueError("usage: profile")

    results = profile_service.get()
    channels = results.get("items", [])
    if not channels:
        print("No YouTube channel found.")
        return

    channel = channels[0]
    snippet = channel.get("snippet", {})
    statistics = channel.get("statistics", {})
    print(f"Name: {snippet.get('title', 'Unknown')}")
    print(f"Description: {snippet.get('description', '')}")
    print(f"Subscribers: {statistics.get('subscriberCount', 'hidden')}")
    print(f"Videos: {statistics.get('videoCount', '0')}")


def logout(args: Sequence[str]) -> None:
    if args:
        raise ValueError("usage: logout")

    from ..youtube.auth import logout as logout_auth

    logout_auth()
    print("Logged out. Local OAuth credentials removed.")


def playlist(args: Sequence[str], playlist_service: Playlist) -> None:
    if not args:
        raise ValueError(
            "usage: playlist <list|create|add|remove|show|edit|delete> ..."
        )

    action = args[0]
    values = args[1:]

    if action == "list":
        if values:
            raise ValueError("usage: playlist list")
        results = playlist_service.list()
        for item in results.get("items", []):
            snippet = item.get("snippet", {})
            print(f"{item.get('id', '')}: {snippet.get('title', 'Untitled')}")
        return

    if action == "create":
        if not values:
            raise ValueError("usage: playlist create <title>")
        result = playlist_service.create(" ".join(values))
        print(f"Playlist created: {result.get('id', '')}")
        return

    if action in {"show", "delete"} and len(values) == 1:
        if action == "show":
            result = playlist_service.show(values[0])
            for item in result.get("items", []):
                snippet = item.get("snippet", {})
                print(f"{item.get('id', '')}: {snippet.get('title', 'Untitled')}")
        else:
            playlist_service.delete(values[0])
            print("Playlist deleted.")
        return

    if action == "edit" and len(values) >= 2:
        playlist_service.edit(values[0], " ".join(values[1:]))
        print("Playlist updated.")
        return

    if action == "add" and len(values) == 2:
        playlist_service.add(values[0], values[1])
        print("Video added to playlist.")
        return

    if action == "remove" and len(values) == 1:
        playlist_service.remove(values[0])
        print("Video removed from playlist.")
        return

    raise ValueError(
        "usage: playlist list | create <title> | add <playlist_id> <video_id> "
        "| remove <playlist_item_id> | show <playlist_id> "
        "| edit <playlist_id> <title> | delete <playlist_id>"
    )


HELP_TEXT = """\
Search & playback
  search <query>                         Search for videos
  play <video_id>                        Play a video in mpv
  pause | resume | stop                  Control the player
  share <video_id>                       Print the video URL

Interactions
  like <video_id>                        Like a video
  dislike <video_id>                     Dislike a video
  remove_rating <video_id>               Remove your rating
  comment <video_id> <text>              Post a comment

Playlists
  playlist list                          List your playlists
  playlist create <title>                Create a private playlist
  playlist show <playlist_id>            List playlist items
  playlist add <playlist_id> <video_id>  Add a video
  playlist remove <playlist_item_id>     Remove an item
  playlist edit <playlist_id> <title>    Rename a playlist
  playlist delete <playlist_id>          Delete a playlist

Account & shell
  history                                Your recent channel activity
  profile                                Your channel details
  logout                                 Delete the saved login token
  help                                   Show this help
  quit                                   Exit

Quote arguments that contain spaces: search "lofi hip hop\""""


def help_command(args: Sequence[str]) -> None:
    if args:
        raise ValueError("usage: help")

    print(HELP_TEXT)


def execute_command(
    command: Command,
) -> None:

    if command.name == "help":
        help_command(command.args)

    elif command.name == "like":
        like(command.args, get_services().interactions)
    elif command.name == "dislike":
        dislike(command.args, get_services().interactions)
    elif command.name == "remove_rating":
        remove_rating(command.args, get_services().interactions)

    elif command.name == "comment":
        comment(command.args, get_services().interactions)

    elif command.name == "share":
        share(command.args)

    elif command.name == "search":
        search(command.args, get_services().search)

    elif command.name == "play":
        play(command.args, get_player())

    elif command.name == "stop":
        stop(command.args, get_player())

    elif command.name == "pause":
        pause(command.args, get_player())

    elif command.name == "resume":
        resume(command.args, get_player())

    elif command.name == "history":
        history(command.args, get_services().history)

    elif command.name == "profile":
        profile(command.args, get_services().profile)

    elif command.name == "logout":
        logout(command.args)

    elif command.name == "playlist":
        playlist(command.args, get_services().playlist)

    elif command.name == "quit":
        if _player is not None:
            _player.stop()
        raise SystemExit

    else:
        print(f"Unknown command: {command.name}")