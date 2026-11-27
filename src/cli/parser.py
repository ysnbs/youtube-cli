import shlex
from dataclasses import dataclass


@dataclass
class Command:
    name: str
    args: list[str]


def parse_command(line: str) -> Command:
    parts = shlex.split(line)

    if not parts:
        return Command(name="", args=[])

    return Command(
        name=parts[0],
        args=parts[1:]
    )