from pathlib import Path

from google.auth.exceptions import RefreshError
from googleapiclient.errors import HttpError

from .parser import parse_command
from .commands import execute_command
from .autocomplete import configure_readline, save_readline_history


def _http_error_message(error: HttpError) -> str:
    reason = getattr(error, "reason", "") or str(error)
    status = getattr(error.resp, "status", "?")
    return f"YouTube API error ({status}): {reason}"


def start_shell() -> None:
    history_file = Path.home() / ".ytcli_history"

    print("🎬 Welcome to ytcli")
    print("Type 'help' for help.")

    configure_readline(str(history_file), 100)

    while True:

        try:
            line = input("yt> ")

            if not line.strip():
                continue

            command = parse_command(line)

            execute_command(command)

        except KeyboardInterrupt:
            print("\nUse 'quit' to exit.")

        except EOFError:
            print("\nGoodbye!")
            break

        except RefreshError:
            print(
                "Error: your saved login has expired or was revoked. "
                "Run 'logout', then retry to log in again."
            )

        except HttpError as error:
            print(_http_error_message(error))

        except (ValueError, RuntimeError, FileNotFoundError) as error:
            # Usage errors, player errors, missing credentials file, bad quoting.
            print(f"Error: {error}")

        except Exception as error:  # keep the shell alive on unexpected errors
            print(f"Unexpected error: {type(error).__name__}: {error}")

        finally:
            save_readline_history(str(history_file))
