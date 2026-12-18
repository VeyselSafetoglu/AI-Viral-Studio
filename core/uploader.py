"""
uploader.py — YouTube video uploader using YouTube Data API v3.
"""
import os
from pathlib import Path
from typing import Optional, Callable, List


def upload(
    video_path: str,
    title: str,
    description: str = "#shorts #viral",
    tags: Optional[List[str]] = None,
    client_secret_file: str = "client_secret.json",
    log: Optional[Callable] = None,
) -> str:
    """
    Uploads a video to YouTube.
    On first run, opens a browser window for OAuth 2.0 authorization.
    Returns: YouTube video ID
    """
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    import pickle

    SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
    TOKEN_FILE = "youtube_token.pkl"

    creds = None
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(client_secret_file):
                raise FileNotFoundError(
                    "client_secret.json not found! "
                    "Download your OAuth 2.0 credentials from Google Cloud Console "
                    f"and save them as '{client_secret_file}'."
                )
            flow = InstalledAppFlow.from_client_secrets_file(client_secret_file, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "wb") as f:
            pickle.dump(creds, f)

    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": (tags or ["shorts", "viral", "trending"])[:500],
            "categoryId": "22",  # People & Blogs
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part=",".join(body.keys()), body=body, media_body=media)

    if log: log(f"[YT] Uploading: {Path(video_path).name}")
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status and log:
            log(f"[YT] Upload progress: {int(status.progress() * 100)}%")

    video_id = response.get("id", "")
    if log: log(f"[YT] Uploaded! https://youtu.be/{video_id}")
    return video_id
