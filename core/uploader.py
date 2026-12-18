"""
uploader.py — YouTube Data API v3 ile video yükleme.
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
    Videoyu YouTube'a yükler.
    İlk kez çalıştırıldığında tarayıcıda OAuth onayı ister.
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
                    f"client_secret.json bulunamadı! "
                    f"Google Cloud Console'dan OAuth 2.0 kimlik bilgilerini indirip "
                    f"'{client_secret_file}' adıyla kaydedin."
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

    if log: log(f"[YT] Yükleniyor: {Path(video_path).name}")
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status and log:
            log(f"[YT] Yükleme: %{int(status.progress() * 100)}")

    video_id = response.get("id", "")
    if log: log(f"[YT] ✅ Yüklendi! https://youtu.be/{video_id}")
    return video_id
