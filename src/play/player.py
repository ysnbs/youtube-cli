from __future__ import annotations

import subprocess
from subprocess import Popen


class Player:

    def __init__(self) -> None:
        self._process: Popen[str] | None = None

    def play(self, video_id: str) -> None:
        if not video_id.strip():
            raise ValueError("video_id cannot be empty")

        self.stop()
        video_url = f"https://www.youtube.com/watch?v={video_id}"

        try:
            self._process = subprocess.Popen(
                ["mpv", "--input-terminal=no", video_url],
                stdin=subprocess.PIPE,
                text=True,
            )
        except FileNotFoundError as error:
            raise RuntimeError(
                "mpv is not installed or is not available on PATH"
            ) from error

    def pause(self) -> None:
        self._send_command("cycle pause")

    def resume(self) -> None:
        self._send_command("set pause no")

    def _send_command(self, command: str) -> None:
        if self._process is None or self._process.poll() is not None:
            raise RuntimeError("no video is currently playing")
        if self._process.stdin is None:
            raise RuntimeError("cannot control the video player")

        self._process.stdin.write(f"{command}\n")
        self._process.stdin.flush()

    def stop(self) -> None:
        if self._process is None:
            return

        if self._process.poll() is None:
            self._process.terminate()
            self._process.wait()

        self._process = None