from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

try:
    import readline
except ImportError:
    readline = None


COMMANDS = (
    "comment", "dislike", "help", "history", "like",
    "logout", "pause", "play", "playlist", "profile", "quit",
    "remove_rating", "resume", "search", "share", "stop",
)

SUBCOMMANDS = {
    "playlist": ("add", "create", "delete", "edit", "list", "remove", "show"),
}


def _candidates(text: str, line: str) -> tuple[str, ...]:
    parts = line.split()
    if len(parts) <= 1 and not line.endswith(" "):
        return tuple(command for command in COMMANDS if command.startswith(text))
    command = parts[0] if parts else ""
    return tuple(
        subcommand
        for subcommand in SUBCOMMANDS.get(command, ())
        if subcommand.startswith(text)
    )


def build_completer() -> Callable[[str, int], str | None]:
    matches: tuple[str, ...] = ()

    def completer(text: str, state: int) -> str | None:
        nonlocal matches
        if state == 0:
            if readline is None:
                return None
            matches = _candidates(text, readline.get_line_buffer())
        return matches[state] if state < len(matches) else None

    return completer


def configure_readline(history_file: str, history_size: int) -> bool:
    if readline is None:
        return False
    readline.set_completer(build_completer())
    readline.parse_and_bind("tab: complete")
    readline.set_history_length(history_size)
    try:
        readline.read_history_file(history_file)
    except FileNotFoundError:
        pass
    return True


def save_readline_history(history_file: str) -> None:
    if readline is None:
        return
    history_path = Path(history_file)
    history_path.parent.mkdir(parents=True, exist_ok=True)
    readline.write_history_file(history_file)
