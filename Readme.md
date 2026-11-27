# 🎬 ytcli

> An interactive YouTube shell for your terminal, written in Python.

`ytcli` opens a `yt>` prompt where you can search YouTube, play videos in
[mpv](https://mpv.io), like, dislike and comment on videos, view your recent
activity and profile, and manage your playlists. It uses the official
**YouTube Data API v3** with **OAuth 2.0**.

```text
🎬 Welcome to ytcli
Type 'help' for help.
yt> search "python fastapi tutorial"
1. title: FastAPI Course for Beginners video_id: tLKKmouUams
2. title: Python FastAPI Tutorial      video_id: 0sOvCWFmrtA
yt> play tLKKmouUams
Video playback started.
yt> like tLKKmouUams
Video liked.
yt> playlist create "Python"
Playlist created: PLxxxxxxxxxxxxxxxx
yt> playlist add PLxxxxxxxxxxxxxxxx tLKKmouUams
Video added to playlist.
yt> quit
```

---

## Table of contents

- [Features](#features)
- [Requirements](#requirements)
- [Setup](#setup)
  - [1. Get Google OAuth credentials](#1-get-google-oauth-credentials)
  - [2. Install locally](#2-install-locally)
  - [3. Or run with Docker](#3-or-run-with-docker)
- [First login](#first-login)
- [Command reference](#command-reference)
- [Project structure](#project-structure)
- [Architecture](#architecture)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)

---

## Features

| Area          | What you can do                                                   |
| ------------- | ----------------------------------------------------------------- |
| 🔎 Search     | Search videos and get their IDs                                   |
| ▶️ Playback   | Play, pause, resume and stop a video in mpv                       |
| ❤️ Rating     | Like, dislike or remove your rating                               |
| 💬 Comments   | Post a top-level comment on a video                               |
| 🔗 Share      | Print the YouTube URL of a video                                  |
| 📂 Playlists  | List, create, show, rename, delete, add and remove videos         |
| 📜 History    | Show your recent channel activity                                 |
| 👤 Profile    | Show your channel name, description, subscribers and video count  |
| ⌨️ Shell      | Tab completion and command history saved between sessions         |

---

## Requirements

| Requirement                         | Why                                                   | Install with |
| ----------------------------------- | ----------------------------------------------------- | ------------ |
| **Python 3.10+**                    | Runs the app                                          | python.org   |
| **mpv**                             | The video player used by `play` / `pause` / `stop`   | system package manager (see below) |
| **yt-dlp**                          | mpv uses it to turn a YouTube URL into a playable stream | `pip` (included in requirements) |
| `google-api-python-client`          | YouTube Data API v3 client                            | `pip` |
| `google-auth`, `google-auth-oauthlib`, `google-auth-httplib2` | OAuth 2.0 login and token refresh | `pip` |
| `pyreadline3` *(Windows only)*      | Tab completion and command history on Windows         | `pip` (installed automatically on Windows) |
| A Google Cloud project              | Provides the OAuth client used to log in              | see [Setup](#1-get-google-oauth-credentials) |

### Installing mpv

mpv is a regular program, not a Python package, so `pip` cannot install it.
It must be on your `PATH`.

```powershell
# Windows
winget install mpv            # or: scoop install mpv  /  choco install mpv
```

```bash
# macOS
brew install mpv

# Debian / Ubuntu
sudo apt install mpv
```

Check it works:

```bash
mpv --version
yt-dlp --version
```

---

## Setup

### 1. Get Google OAuth credentials

1. Open the [Google Cloud Console](https://console.cloud.google.com/) and
   create a project (or pick an existing one).
2. Go to **APIs & Services → Library** and enable **YouTube Data API v3**.
3. Go to **APIs & Services → OAuth consent screen**, choose **External**, and
   add your own Google account under **Test users**.
4. Go to **APIs & Services → Credentials → Create credentials → OAuth client ID**
   and pick **Desktop app**.
5. Download the JSON file and save it as:

   ```text
   credentials/client_secret.json
   ```

> 🔒 `credentials/`, `data/` and `.env` are listed in `.gitignore`.
> Never commit `client_secret.json` or `token.json`.

### 2. Install locally

From the project root:

```powershell
# create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# install dependencies
pip install -r requirements.txt
# or install the project itself (add [dev] to get pytest)
pip install -e ".[dev]"
```

Start the shell:

```powershell
python -m src.main
```

### 3. Or run with Docker

The `docker-compose.yaml` mounts your credentials (read-only), the token
folder and the source code into the container:

```powershell
docker compose build
docker compose run --rm --service-ports ytcli
```

Or with plain Docker:

```powershell
docker build -t ytcli .
docker run -it --rm -p 8080:8080 `
  -v ${PWD}/credentials:/app/credentials:ro `
  -v ${PWD}/data:/app/data `
  ytcli
```

`-it` is required: `-i` keeps input open and `-t` gives the container a
terminal, otherwise the `yt>` prompt cannot read what you type.

The first login works inside the container too: the image sets
`OAUTH_BIND_ADDR=0.0.0.0`, so the sign-in redirect to `localhost:8080`
reaches the container through the published port (`-p 8080:8080` or
`--service-ports`).

> ⚠️ **Playback inside Docker:** the image includes mpv and yt-dlp, but a
> Linux container has no screen or sound by default. To watch videos from the
> container you need a display server (for example an X server on Windows,
> passed in with `DISPLAY`). Otherwise use Docker for the API commands
> (search, playlists, likes…) and run ytcli locally to watch videos.

---

## First login

Commands that talk to YouTube need your account. The first time you run one
(for example `search`), ytcli:

1. Prints a Google sign-in URL in the terminal.
2. Waits for Google to redirect back to `http://localhost:8080`.

Open the URL in your browser, sign in with the test user you added, and
accept the permissions. The token is saved to `data/token.json` and refreshed
automatically, so you only log in once.

To sign out, run `logout` (it deletes `data/token.json`). The next YouTube
command after restarting asks you to log in again.

> The app requests the `youtube.force-ssl` scope, which allows reading your
> account and writing likes, comments and playlists.

---

## Command reference

Arguments with spaces must be quoted: `search "lofi hip hop"`.
Every command takes **video IDs** (the `v=` part of a YouTube URL), which you
get from `search`.

### Search & playback

| Command               | Description                                  |
| --------------------- | -------------------------------------------- |
| `search <query>`      | Search for up to 10 videos                   |
| `play <video_id>`     | Open the video in mpv (stops the current one)|
| `pause`               | Toggle pause                                 |
| `resume`              | Resume playback                              |
| `stop`                | Close the player                             |
| `share <video_id>`    | Print `https://www.youtube.com/watch?v=<id>` |

### Interactions

| Command                       | Description                 |
| ----------------------------- | --------------------------- |
| `like <video_id>`             | Like a video                |
| `dislike <video_id>`          | Dislike a video             |
| `remove_rating <video_id>`    | Remove your like or dislike |
| `comment <video_id> <text>`   | Post a comment              |

### Playlists

| Command                                    | Description                                  |
| ------------------------------------------ | -------------------------------------------- |
| `playlist list`                            | List your playlists with their IDs           |
| `playlist create <title>`                  | Create a **private** playlist                |
| `playlist show <playlist_id>`              | List items (prints the **playlist item ID**) |
| `playlist add <playlist_id> <video_id>`    | Add a video                                  |
| `playlist remove <playlist_item_id>`       | Remove an item (use the ID from `show`)      |
| `playlist edit <playlist_id> <new title>`  | Rename a playlist                            |
| `playlist delete <playlist_id>`            | Delete a playlist                            |

### Account & shell

| Command    | Description                                              |
| ---------- | -------------------------------------------------------- |
| `history`  | Your 10 most recent channel activities                   |
| `profile`  | Your channel name, description, subscribers, video count |
| `logout`   | Delete the saved OAuth token                             |
| `help`     | List all commands                                        |
| `quit`     | Stop the player and exit (`Ctrl+D` also works; `Ctrl+C` does not exit) |

**Shell shortcuts:** `Tab` completes commands and `playlist` sub-commands.
`↑` / `↓` go through previous commands, saved in `~/.ytcli_history`.

> ℹ️ `history` shows your channel **activity** (uploads, likes, playlist
> additions). YouTube no longer exposes watch history through the public API.

---

## Project structure

```text
ytb_cli/
├── credentials/
│   └── client_secret.json   # your OAuth client (not committed)
├── data/
│   └── token.json           # saved login token (not committed)
├── src/
│   ├── main.py              # entry point: python -m src.main
│   ├── cli/
│   │   ├── shell.py         # the yt> loop
│   │   ├── parser.py        # splits a line into command + args (shlex)
│   │   ├── commands.py      # one function per command + dispatcher
│   │   ├── factory.py       # builds the YouTube services once (lazy)
│   │   └── autocomplete.py  # Tab completion + saved history (readline)
│   ├── youtube/
│   │   ├── auth.py          # OAuth 2.0 login / logout / token refresh
│   │   ├── client.py        # wrapper around the YouTube Data API v3
│   │   ├── search.py
│   │   ├── interaction.py   # like / dislike / comment
│   │   ├── playlist.py
│   │   ├── history.py
│   │   └── profile.py
│   └── play/
│       └── player.py        # starts and controls mpv
├── Dockerfile               # python:3.12-slim + mpv + yt-dlp
├── .dockerignore
├── docker-compose.yaml
├── pyproject.toml
└── requirements.txt
```

---

## Architecture

```text
        you type: play abc123
                 │
                 ▼
   shell.py ──► parser.py ──► commands.py
                                  │
                ┌─────────────────┴──────────────────┐
                ▼                                    ▼
      youtube/* services                     play/player.py
                │                                    │
        youtube/client.py                     mpv (+ yt-dlp)
                │                                    │
        youtube/auth.py (OAuth)                      ▼
                │                             video window
                ▼
       YouTube Data API v3
```

- **shell** reads a line, **parser** splits it into a command and its
  arguments, and **commands** checks the arguments and calls a service.
- Services are created the first time a command needs them, so `help`,
  `share`, `quit` and the player commands work without logging in.
- Errors (wrong arguments, API errors, an expired login) print a short
  message and the `yt>` prompt keeps running.
- **player** starts mpv as a child process and sends it commands through
  stdin (`cycle pause`, `set pause no`).

---

## Troubleshooting

| Problem | Fix |
| ------- | --- |
| `mpv is not installed or is not available on PATH` | Install mpv and reopen your terminal |
| mpv opens and closes right away / "unrecognized file format" | Install or update yt-dlp: `pip install -U yt-dlp` |
| `FileNotFoundError: credentials/client_secret.json` | Download the OAuth client JSON (see [Setup](#1-get-google-oauth-credentials)) |
| `Error 403: access_denied` when logging in | Add your account as a **Test user** on the OAuth consent screen |
| `quotaExceeded` | The daily API quota is used up (each search costs 100 units of the 10,000 per day) |
| `your saved login has expired or was revoked` | Run `logout`, restart, and log in again |
| Tab completion does nothing on Windows | `pip install pyreadline3` |
| Login redirect does not reach the Docker container | Make sure port 8080 is published (`-p 8080:8080`, or `docker compose run --service-ports`) |
| Emoji / `UnicodeEncodeError` in an old Windows console | Use Windows Terminal, or set `PYTHONIOENCODING=utf-8` |

---

## Roadmap

- [x] Interactive shell, parser and dispatcher
- [x] YouTube API client and search
- [x] OAuth 2.0 login, logout and token refresh
- [x] Like, dislike, comment, share, history, profile
- [x] Playlist management
- [x] mpv playback with pause / resume / stop
- [x] Tab completion and saved command history
- [x] `help` command
- [x] Friendly error messages instead of tracebacks
- [ ] Rich tables for results
- [ ] Local cache (`cache clear`) and settings (`config show/reset`)
- [ ] Unit tests with a mocked API, CI/CD
