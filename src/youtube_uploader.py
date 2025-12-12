from pathlib import Path
from typing import Optional


class YouTubeUploader:
    def __init__(self):
        # Test-mode stub: no real YouTube API calls
        pass

    def upload(self, video_path: Optional[Path], title: str, description: str) -> None:
        print("[youtube] TEST MODE: uploader disabled.")
        if video_path is None:
            print("[youtube] No video provided.")
            return

        print(f"[youtube] Would upload video: {video_path}")
        print(f"[youtube] Title: {title}")
        print(f"[youtube] Description (first 120 chars): {description[:120]}...")
        # No API calls, no OAuth, no network