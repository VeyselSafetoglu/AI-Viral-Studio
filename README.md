# AI Viral Studio

**AI Viral Studio** is a modular, open-source Python desktop application that automates the end-to-end production of YouTube Shorts and vertical (9:16) short-form videos. It unifies video discovery, viral hook/script generation, neural text-to-speech, word-level subtitle generation, smart face-tracked reframing, and YouTube Data API v3 uploading in a single clean interface.

> **Security:** This repository contains zero API keys, OAuth credentials, or personal data. All credentials remain strictly local on your machine and are excluded from version control via `.gitignore`.

---

## Purpose

Creating short-form content involves many repetitive technical steps—searching for footage, reframing to vertical 9:16, generating voiceovers, timing subtitles, and uploading. AI Viral Studio automates those steps into one streamlined workflow so creators can focus on ideas and quality instead of switching between tools.

---

## Workflow (Pipeline)

```mermaid
flowchart LR
    A["1. Source Footage\n(yt-dlp / Pexels / Pixabay)"] --> B["2. Hook & Script\n(29 templates, offline)"]
    B --> C["3. Neural Voiceover\n(Edge-TTS)"]
    C --> D["4. Transcription\n(faster-whisper + FFmpeg)"]
    A --> E["5. Smart 9:16 Reframe\n(OpenCV Face Tracking + Ken Burns)"]
    D --> F["6. Hormozi-Style Subtitles\n(ASS + FFmpeg)"]
    E --> F
    F --> G["7. Output (output/)"]
    G --> H["8. YouTube Upload\n(Data API v3, optional)"]
```

| Stage | Module | Responsibility |
| :--- | :--- | :--- |
| Discovery | `core/finder.py` | Search and download viral Shorts via `yt-dlp`, or fetch stock videos from Pexels/Pixabay |
| Scripting | `core/hooks.py` | Generate full scripts instantly offline using 29 proven hook templates (no AI model required) |
| Voiceover | `core/voice.py` | Free, natural neural TTS powered by Microsoft Edge-TTS (English & Turkish voices included) |
| Transcription | `core/transcriber.py` | Audio extraction with FFmpeg and fast speech-to-text with `faster-whisper` |
| Vertical Reframe | `core/reframe.py` | OpenCV Haar Cascade face tracking to crop 1080x1920 with optional Ken Burns zoom |
| Subtitles | `core/subtitler.py` | Dynamic Hormozi-style `.ass` subtitle generation burned in with FFmpeg |
| Orchestration | `core/pipeline.py` | Runs the complete production pipeline in a clean, isolated temp workspace |
| Uploading | `core/uploader.py` | Direct YouTube upload via OAuth 2.0 and YouTube Data API v3 |

---

## Requirements

- **Python 3.10+** (recommended: 3.12)
- **FFmpeg** installed and available in your system `PATH`
- Internet connection (only for `edge-tts`, video search, and optional YouTube uploads)

---

## Installation

1. **Clone the repository:**
   ```powershell
   git clone https://github.com/VeyselSafetoglu/AI-Viral-Studio.git
   cd AI-Viral-Studio
   ```

2. **Create a virtual environment (recommended):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Verify FFmpeg installation:**
   ```powershell
   ffmpeg -version
   ```

---

## Configuring API Keys & YouTube Upload

All API keys are **optional** and are only required for the specific features that use them.

### 1. Create your local config file
Copy `config.example.json` to `config.json` (or enter and save your keys directly inside the app's **Settings** tab):

```powershell
copy config.example.json config.json
```

```json
{
  "pexels_api_key": "",
  "pixabay_api_key": "",
  "youtube_client_secret": "client_secret.json",
  "edge_tts_voice": "en-US-JennyNeural",
  "whisper_model": "tiny",
  "output_dir": "output",
  "temp_dir": "temp"
}
```

### 2. Stock Video API Keys (Optional)
- **Pexels:** Create a free account at [pexels.com/api](https://www.pexels.com/api/), generate an API key, and paste it into `pexels_api_key`.
- **Pixabay:** Get a free API key at [pixabay.com/api/docs](https://pixabay.com/api/docs/) and paste it into `pixabay_api_key`.

> Searching/downloading via `yt-dlp` and generating offline hooks/scripts require **no API keys**.

### 3. YouTube Data API v3 Setup (Optional, for Direct Upload)
1. Create a new project in [Google Cloud Console](https://console.cloud.google.com/).
2. Go to **APIs & Services -> Library** and enable **YouTube Data API v3**.
3. Configure the **OAuth consent screen** (add your Google account as a test user while in testing mode).
4. Go to **Credentials -> Create Credentials -> OAuth client ID** and choose **Desktop app**.
5. Download the JSON file and save it in the project root as **`client_secret.json`**.
6. On your first upload, a browser window will open asking for OAuth consent. Once approved, a local **`youtube_token.pkl`** file is created for future uploads.

---

## Running the App

On Windows, double-click or run the launcher script:

```powershell
.\start.bat
```

Or launch directly with Python:

```powershell
python main.py
```

Exported videos are saved to the `output/` directory.

---

## Project Structure

```text
AI-Viral-Studio/
├── main.py              # Application entry point
├── gui.py               # CustomTkinter desktop interface
├── config.py            # Local config.json manager
├── config.example.json  # Blank configuration template
├── requirements.txt     # Python dependencies
├── start.bat            # Windows launcher script
├── .gitignore           # Excludes secrets, tokens, caches, and media
└── core/
    ├── finder.py        # yt-dlp and Pexels/Pixabay video search
    ├── hooks.py         # 29 viral hook templates and script generator
    ├── voice.py         # Microsoft Edge-TTS voiceover engine
    ├── transcriber.py   # faster-whisper transcription and FFmpeg extraction
    ├── reframe.py       # OpenCV face-tracked 9:16 crop + Ken Burns zoom
    ├── subtitler.py     # Hormozi-style ASS subtitle generator & burner
    ├── pipeline.py      # End-to-end production orchestrator
    └── uploader.py      # YouTube Data API v3 uploader
```

---

## Security & Privacy

The following files are automatically ignored by `.gitignore`:
- `config.json` (your local API keys)
- `client_secret.json` / `client_secrets.json` (Google OAuth client secrets)
- `youtube_token.pkl` / `yt_token.json` (local OAuth session tokens)
- `output/`, `temp/`, and all generated media files (`.mp4`, `.mp3`, `.wav`, `.ass`, `.srt`)

Never commit personal credentials or tokens to a public repository.
