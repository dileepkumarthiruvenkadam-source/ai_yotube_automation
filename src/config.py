from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

@dataclass
class Config:
    base_dir: Path = BASE_DIR
    output_dir: Path = BASE_DIR / "output"

    # 🔴 Upload toggle: controls real YouTube uploads
    upload_enabled: bool = False      # False = TEST MODE (no upload)
                                      # True  = Upload to YouTube

    def ensure_dirs(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)