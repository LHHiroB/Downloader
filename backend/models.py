from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from enum import Enum

class TaskStatus(str, Enum):
    PENDING = "pending"
    DOWNLOADING = "downloading"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    PAUSED = "paused"

class DownloadTask(BaseModel):
    id: str
    url: str
    title: str = "Unknown"
    thumbnail: str = ""
    platform: str = "Unknown"
    quality_id: str = "best"
    quality_name: str = "Best Quality"
    progress: float = 0.0
    speed: str = "0 B/s"
    eta: str = "Unknown"
    status: TaskStatus = TaskStatus.PENDING
    output_path: Optional[str] = None
    created_time: float = 0.0

class TaskCreateRequest(BaseModel):
    url: str
    title: str = "Unknown"
    thumbnail: str = ""
    quality_id: str = "best"
    quality_name: str = "Best Quality"

class VideoFormat(BaseModel):
    format_id: str
    name: str

class ScanRequest(BaseModel):
    url: str

class ScanResponse(BaseModel):
    title: str
    duration: str
    thumbnail: str
    formats: List[VideoFormat]

class SettingsResponse(BaseModel):
    concurrent_workers: int
    downloads_dir: str
