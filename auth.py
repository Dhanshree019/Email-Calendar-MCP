from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
CREDENTIALS_FILE = Path("credentials.json")
TOKEN_FILE = Path("token.json")


def load_credentials() -> Credentials:
    """Used by the MCP server. Never opens a browser."""
    if not TOKEN_FILE.exists():
        raise RuntimeError("Not logged in. Run `python auth.py` first.")

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if creds.valid:
        return creds

    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json())
        return creds

    raise RuntimeError("Login expired. Run `python auth.py` again.")


def login() -> None:
    """One-time interactive login. Run this yourself in a terminal."""
    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
    creds = flow.run_local_server(port=0)
    TOKEN_FILE.write_text(creds.to_json())
    print("Login successful. token.json saved.")


if __name__ == "__main__":
    login()