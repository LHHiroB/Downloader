import asyncio
import logging
from .models import DownloadTask, TaskStatus
from .downloader import Downloader

logger = logging.getLogger(__name__)

async def download_worker(name: str, queue: asyncio.Queue, active_tasks: dict, active_processes: dict):
    """Worker coroutine that processes download tasks from the queue."""
    logger.info(f"Worker {name} started.")
    while True:
        task_id = await queue.get()
        task: DownloadTask = active_tasks.get(task_id)
        
        if not task:
            queue.task_done()
            continue
            
        if task.status == TaskStatus.PAUSED:
             # If picked up but paused, just put it back or leave it. 
             # For MVP, we will handle pause by re-queueing or just skipping if stopped.
             queue.task_done()
             continue
             
        if task.status not in (TaskStatus.PENDING, TaskStatus.DOWNLOADING):
            queue.task_done()
            continue

        try:
            downloader = Downloader(task)
            await downloader.download(active_processes)
        except asyncio.CancelledError:
            logger.info(f"Worker {name} cancelled task {task_id}")
            task.status = TaskStatus.PAUSED
        except Exception as e:
            logger.error(f"Worker {name} failed on task {task_id}: {e}")
            task.status = TaskStatus.FAILED
        finally:
            if task_id in active_processes:
                del active_processes[task_id]
            queue.task_done()
