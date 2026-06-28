import asyncio
import uuid
import time
from typing import Dict, List, Optional
from .models import DownloadTask, TaskStatus
from .settings import DEFAULT_CONCURRENT_WORKERS
from .workers import download_worker

class QueueManager:
    def __init__(self):
        self.queue: asyncio.Queue = asyncio.Queue()
        self.active_tasks: Dict[str, DownloadTask] = {}
        self.active_processes: Dict[str, asyncio.subprocess.Process] = {}
        self.workers: List[asyncio.Task] = []
        self.max_workers: int = DEFAULT_CONCURRENT_WORKERS
        self.is_running: bool = False

    def get_all_tasks(self) -> List[DownloadTask]:
        return list(self.active_tasks.values())

    def add_task(self, url: str, title: str, thumbnail: str, quality_id: str = "best", quality_name: str = "Best Quality") -> DownloadTask:
        # Prevent duplicates for MVP
        for existing in self.active_tasks.values():
            if existing.url == url and existing.status in (TaskStatus.COMPLETED, TaskStatus.DOWNLOADING):
                # We could skip, but let's just allow it or mark skipped if strictly matching
                pass

        task = DownloadTask(
            id=str(uuid.uuid4()),
            url=url,
            title=title,
            thumbnail=thumbnail,
            quality_id=quality_id,
            quality_name=quality_name,
            created_time=time.time()
        )
        self.active_tasks[task.id] = task
        if self.is_running:
            self.queue.put_nowait(task.id)
        return task
        if self.is_running:
            self.queue.put_nowait(task.id)
        return task

    def remove_task(self, task_id: str) -> bool:
        if task_id in self.active_tasks:
            task = self.active_tasks[task_id]
            if task.status == TaskStatus.DOWNLOADING:
                self.pause_task(task_id)
            del self.active_tasks[task_id]
            return True
        return False

    def start(self) -> None:
        if self.is_running:
            return
        
        self.is_running = True
        
        # Re-queue pending tasks
        for task in self.active_tasks.values():
            if task.status == TaskStatus.PENDING:
                self.queue.put_nowait(task.id)
            elif task.status == TaskStatus.PAUSED:
                task.status = TaskStatus.PENDING
                self.queue.put_nowait(task.id)

        # Start workers
        for i in range(self.max_workers):
            worker = asyncio.create_task(download_worker(f"worker-{i}", self.queue, self.active_tasks, self.active_processes))
            self.workers.append(worker)

    def pause(self) -> None:
        self.is_running = False
        # Mark all pending/downloading as paused
        for task_id, task in self.active_tasks.items():
            if task.status in (TaskStatus.PENDING, TaskStatus.DOWNLOADING):
                self.pause_task(task_id)
        
        self.stop_workers()

    def pause_task(self, task_id: str) -> None:
        if task_id in self.active_tasks:
            task = self.active_tasks[task_id]
            if task.status == TaskStatus.DOWNLOADING:
                process = self.active_processes.get(task_id)
                if process:
                    try:
                        process.terminate()
                    except Exception:
                        pass
            if task.status in (TaskStatus.PENDING, TaskStatus.DOWNLOADING):
                task.status = TaskStatus.PAUSED

    def resume_task(self, task_id: str) -> None:
        if task_id in self.active_tasks:
            task = self.active_tasks[task_id]
            if task.status == TaskStatus.PAUSED:
                task.status = TaskStatus.PENDING
                if self.is_running:
                    self.queue.put_nowait(task_id)

    def resume(self) -> None:
        self.start()

    def stop_workers(self) -> None:
        for worker in self.workers:
            worker.cancel()
        self.workers.clear()
        
    def stop(self) -> None:
        self.pause()
        # Clean up queue
        while not self.queue.empty():
            self.queue.get_nowait()
            self.queue.task_done()
