import os
from pathlib import Path
from typing import Optional

import pyttsx3


class TTSClient:
    def __init__(self, config):
        # Initialize offline TTS engine
        self.engine = pyttsx3.init()
        self.output_dir = config.output_dir

        # Optional: tweak voice rate / volume
        self.engine.setProperty("rate", 180)   # words per minute
        self.engine.setProperty("volume", 1.0) # max volume

        # Optional: choose voice (Mac usually has multiple)
        # voices = self.engine.getProperty("voices")
        # for i, v in enumerate(voices):
        #     print(i, v.name)
        # self.engine.setProperty("voice", voices[0].id)

    def synthesize(self, script: str, topic: str = "video") -> Optional[Path]:
        print("[tts] Generating audio with offline pyttsx3...")

        # You can limit text here if needed, but no quota issues anymore:
        text = script  # full script

        safe_topic = topic.replace(" ", "-").lower()
        audio_path = self.output_dir / f"{safe_topic}_voice.aiff"  # macOS likes aiff/wav

        # pyttsx3 can save to file using save_to_file
        self.engine.save_to_file(text, str(audio_path))
        self.engine.runAndWait()

        if not audio_path.exists():
            print("[tts] Failed to create audio file.")
            return None

        print(f"[tts] Audio saved to {audio_path}")
        return audio_path