import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow


SCOPES = [
    "https://www.googleapis.com/auth/youtube.force-ssl"
]

BASE_DIR = Path(__file__).resolve().parent.parent.parent

CLIENT_SECRET_FILE = BASE_DIR / "credentials" / "client_secret.json"
TOKEN_FILE = BASE_DIR / "data" / "token.json"

# Address the temporary OAuth callback server listens on. Keep "localhost"
# locally; inside Docker set OAUTH_BIND_ADDR=0.0.0.0 so the published port
# can reach it. The redirect URI stays http://localhost:<port>/ either way.
OAUTH_BIND_ADDR = os.getenv("OAUTH_BIND_ADDR", "localhost")
OAUTH_PORT = int(os.getenv("OAUTH_PORT", "8080"))


def authenticate() -> Credentials:

    credentials = None

    if TOKEN_FILE.exists():

        credentials = Credentials.from_authorized_user_file(
            TOKEN_FILE,
            SCOPES
        )

    if not credentials or not credentials.valid:

        if (
            credentials
            and credentials.expired
            and credentials.refresh_token
        ):
            credentials.refresh(Request())

        else:

            flow = InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRET_FILE,
                SCOPES
            )

            credentials = flow.run_local_server(
                host="localhost",
                bind_addr=OAUTH_BIND_ADDR,
                port=OAUTH_PORT,
                open_browser=False
            )

        TOKEN_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        TOKEN_FILE.write_text(
            credentials.to_json()
        )

    return credentials


def logout() -> None:
    try:
        TOKEN_FILE.unlink()
    except FileNotFoundError:
        return