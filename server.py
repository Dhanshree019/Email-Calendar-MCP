from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from mcp.server.fastmcp import FastMCP

from auth import load_credentials

# 1. Create the server and give it a name
mcp = FastMCP("email-calendar-assistant")


def get_gmail_service():
    return build("gmail", "v1", credentials=load_credentials())


# 2. Register a function as a tool
@mcp.tool()
def search_emails(query: str, max_results: int = 10) -> list[dict]:
    """Search the user's Gmail and return short summaries of matching emails.

    Use Gmail search syntax in `query`, for example:
    - "from:alice@example.com"
    - "is:unread after:2026/12/01"
    - "subject:invoice has:attachment"
    Returns id, sender, subject, date and a short snippet for each email.
    Use the id with a read tool to get the full email body.
    """
    max_results = max(1, min(max_results, 25))  # keep between 1 and 25

    try:
        service = get_gmail_service()
        result = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )

        emails = []
        for msg in result.get("messages", []):
            detail = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=msg["id"],
                    format="metadata",
                    metadataHeaders=["From", "Subject", "Date"],
                )
                .execute()
            )
            headers = {h["name"]: h["value"] for h in detail["payload"]["headers"]}
            emails.append(
                {
                    "id": msg["id"],
                    "from": headers.get("From", ""),
                    "subject": headers.get("Subject", "(no subject)"),
                    "date": headers.get("Date", ""),
                    "snippet": detail.get("snippet", ""),
                }
            )
        return emails

    except HttpError as e:
        raise RuntimeError(f"Gmail API error: {e}") from e


# 3. Start the server
if __name__ == "__main__":
    mcp.run(transport="stdio")