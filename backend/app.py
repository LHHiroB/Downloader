from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List
import asyncio
import sys
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from .models import TaskCreateRequest, SettingsResponse, DownloadTask, ScanRequest, ScanResponse
from .queue_manager import QueueManager
from .downloader import scan_video
from .settings import FRONTEND_DIR, DEFAULT_CONCURRENT_WORKERS, DOWNLOADS_DIR
from .database import load_history, save_history

app = FastAPI(title="Video Downloader API")
queue_manager = QueueManager()

# Load history on startup
@app.on_event("startup")
async def startup_event():
    history = load_history()
    for task_data in history:
        task = DownloadTask(**task_data)
        queue_manager.active_tasks[task.id] = task

@app.on_event("shutdown")
async def shutdown_event():
    queue_manager.stop()
    save_history(queue_manager.get_all_tasks())

@app.post("/api/scan", response_model=ScanResponse)
async def api_scan_video(request: ScanRequest):
    logger.info(f"Received scan request for URL: {request.url}")
    try:
        info = await scan_video(request.url)
        duration_s = info.get("duration")
        if duration_s is None:
            duration_s = 0
        mins, secs = divmod(int(duration_s), 60)
        hours, mins = divmod(mins, 60)
        dur_str = f"{hours}:{mins:02}:{secs:02}" if hours else f"{mins}:{secs:02}"
        return ScanResponse(
            title=info.get("title", "Unknown Title"),
            duration=dur_str,
            thumbnail=info.get("thumbnail", ""),
            formats=info.get("parsed_formats", [])
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tasks")
async def add_tasks(request: TaskCreateRequest):
    if not request.url.strip():
        raise HTTPException(status_code=400, detail="URL cannot be empty")
        
    task = queue_manager.add_task(
        request.url.strip(), 
        request.title, 
        request.thumbnail, 
        request.quality_id, 
        request.quality_name
    )
    return {"message": "Task added", "task": task}

@app.delete("/api/tasks/{task_id}")
async def remove_task(task_id: str):
    success = queue_manager.remove_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found or cannot be removed")
    return {"message": "Task removed"}

@app.post("/api/start")
async def start_queue():
    queue_manager.start()
    return {"message": "Queue started"}

@app.post("/api/tasks/{task_id}/pause")
async def pause_task(task_id: str):
    queue_manager.pause_task(task_id)
    return {"message": "Task paused"}

@app.post("/api/tasks/{task_id}/resume")
async def resume_task(task_id: str):
    queue_manager.resume_task(task_id)
    return {"message": "Task resumed"}

@app.post("/api/pause")
async def pause_queue():
    queue_manager.pause()
    return {"message": "Queue paused"}

@app.post("/api/resume")
async def resume_queue():
    queue_manager.resume()
    return {"message": "Queue resumed"}

@app.get("/api/tasks", response_model=List[DownloadTask])
async def get_tasks():
    return queue_manager.get_all_tasks()

@app.get("/api/settings", response_model=SettingsResponse)
async def get_settings():
    return SettingsResponse(
        concurrent_workers=queue_manager.max_workers,
        downloads_dir=str(DOWNLOADS_DIR)
    )

# Mount frontend files
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

@app.get("/")
async def serve_frontend():
    return FileResponse(str(FRONTEND_DIR / "index.html"))
