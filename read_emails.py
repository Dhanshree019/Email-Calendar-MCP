from googleapiclient.discovery import build

from auth import load_credentials


def main():
    creds = load_credentials()
    service = build("gmail", "v1", credentials=creds)

    # Ask Gmail for the IDs of the 5 latest messages
    result = service.users().messages().list(userId="me", maxResults=5).execute()
    messages = result.get("messages", [])

    if not messages:
        print("No messages found.")
        return

    for msg in messages:
        # The list only gives IDs, so fetch the details of each one
        detail = (
            service.users()
            .messages()
            .get(
                userId="me",
                id=msg["id"],
                format="metadata",
                metadataHeaders=["Subject", "From"],
            )
            .execute()
        )
        headers = {h["name"]: h["value"] for h in detail["payload"]["headers"]}
        print(f"From:    {headers.get('From', '(unknown)')}")
        print(f"Subject: {headers.get('Subject', '(no subject)')}")
        print("-" * 40)


if __name__ == "__main__":
    main()