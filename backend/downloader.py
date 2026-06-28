import asyncio
import logging
import os
import json
import re
from .settings import YTDLP_PATH, FFMPEG_PATH, FFPROBE_PATH, DOWNLOADS_DIR
from .models import DownloadTask, TaskStatus

logger = logging.getLogger(__name__)

import subprocess

async def scan_video(url: str) -> dict:
    logger.info(f"scan_video called for URL: {url}")
    try:
        def run_scan():
            cmd = [str(YTDLP_PATH), "--dump-json", "--no-playlist", "--no-warnings", url]
            logger.info(f"Executing: {' '.join(cmd)}")
            return subprocess.run(
                cmd,
                capture_output=True,
                check=False
            )
        process = await asyncio.to_thread(run_scan)
        stdout = process.stdout
        stderr = process.stderr
        logger.info(f"Scan finished. Return code: {process.returncode}")
    except FileNotFoundError:
        logger.error(f"FileNotFoundError: {YTDLP_PATH}")
        raise Exception(f"yt-dlp executable not found at {YTDLP_PATH}. Please ensure it exists.")
        
    if process.returncode != 0:
        err_msg = stderr.decode('utf-8', errors='ignore')
        logger.error(f"yt-dlp scan failed: {err_msg}")
        raise Exception(f"yt-dlp failed: {err_msg}")
        
    try:
        raw_out = stdout.decode('utf-8', errors='ignore')
        logger.info(f"yt-dlp stdout received ({len(raw_out)} chars)")
        info = json.loads(raw_out)
    except json.JSONDecodeError:
        logger.error(f"JSON Parse Error. Raw stdout snippet: {raw_out[:500]}")
        raise Exception(f"Failed to parse yt-dlp output. Output start: {raw_out[:100]}")
    
    available_heights = set()
    for f in info.get("formats", []):
        h = f.get("height")
        vcodec = f.get("vcodec")
        if h and vcodec and vcodec != 'none':
            available_heights.add(h)
    
    sorted_heights = sorted(list(available_heights), reverse=True)
    
    parsed_formats = []
    parsed_formats.append({"format_id": "bestvideo+bestaudio/best", "name": "Best Quality"})
    for h in sorted_heights:
        parsed_formats.append({"format_id": f"bestvideo[height<={h}]+bestaudio/best", "name": f"{h}p"})
    parsed_formats.append({"format_id": "bestaudio/best", "name": "Audio Only"})
    
    info["parsed_formats"] = parsed_formats
    return info

class Downloader:
    def __init__(self, task: DownloadTask):
        self.task = task
        self.ytdlp = YTDLP_PATH
        self.ffmpeg = FFMPEG_PATH
        self.ffprobe = FFPROBE_PATH
        self.process = None

    async def download(self, active_processes: dict) -> None:
        """Main download entry point."""
        await asyncio.to_thread(self._download_sync, active_processes)
        
    def _download_sync(self, active_processes: dict) -> None:
        self.task.status = TaskStatus.DOWNLOADING
        logger.info(f"Starting download for task {self.task.id}: {self.task.url}")
        
        fmt = self.task.quality_id
        
        # Output template: Downloads/title.ext
        output_template = str(DOWNLOADS_DIR / "%(title)s.%(ext)s")
        
        cmd = [
            str(self.ytdlp),
            "--no-playlist",
            "--newline",
            "-f", fmt,
            "--ffmpeg-location", str(self.ffmpeg.parent),
            "-o", output_template,
            self.task.url
        ]

        import subprocess
        try:
            logger.info(f"Executing yt-dlp download: {' '.join(cmd)}")
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors='ignore',
                bufsize=1,
                universal_newlines=True
            )
            active_processes[self.task.id] = self.process
        except FileNotFoundError:
            logger.error(f"yt-dlp executable not found at {self.ytdlp}")
            self.task.status = TaskStatus.FAILED
            return
        except Exception as e:
            logger.error(f"Failed to start yt-dlp: {e}")
            self.task.status = TaskStatus.FAILED
            return

        regex = re.compile(r"\[download\]\s+(?P<percent>[0-9\.]+)\%\s+of\s+.*?\s+at\s+(?P<speed>[0-9\.]+[a-zA-Z]+/s)\s+ETA\s+(?P<eta>[0-9:]+)")
        
        try:
            for line in self.process.stdout:
                line_str = line.strip()
                logger.info(f"[yt-dlp {self.task.id[:4]}] {line_str}")
                
                # Check for pause
                if self.task.status == TaskStatus.PAUSED:
                    self.process.terminate()
                    break

                match = regex.search(line_str)
                if match:
                    progress = float(match.group('percent'))
                    speed = match.group('speed')
                    eta = match.group('eta')
                    self.report_progress(progress, speed, eta)
            
            self.process.wait()
            
            if self.task.status != TaskStatus.PAUSED:
                if self.process.returncode == 0:
                    self.task.status = TaskStatus.COMPLETED
                    self.task.progress = 100.0
                    self.task.speed = "0 B/s"
                    self.task.eta = "Done"
                else:
                    self.task.status = TaskStatus.FAILED
                    
        except Exception as e:
            logger.error(f"Error downloading: {e}")
            if self.process:
                try:
                    self.process.terminate()
                except:
                    pass
            self.task.status = TaskStatus.FAILED

    def report_progress(self, progress: float, speed: str, eta: str) -> None:
        """Update the task model with current progress."""
        self.task.progress = progress
        self.task.speed = speed
        self.task.eta = eta
        logger.debug(f"Task {self.task.id}: {progress}% | {speed} | {eta}")
