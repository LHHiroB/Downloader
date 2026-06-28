import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = BASE_DIR / "backend"
FRONTEND_DIR = BASE_DIR / "frontend"
DOWNLOADS_DIR = BASE_DIR / "Downloads"

# Ensure Downloads directory exists
os.makedirs(DOWNLOADS_DIR, exist_ok=True)

# Binaries
LIB_DIR = BACKEND_DIR / "lib"
YTDLP_PATH = LIB_DIR / "yt-dlp.exe"
FFMPEG_PATH = LIB_DIR / "ffmpeg.exe"
FFPROBE_PATH = LIB_DIR / "ffprobe.exe"

# Default configurations
DEFAULT_CONCURRENT_WORKERS = 3
