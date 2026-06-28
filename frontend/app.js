document.addEventListener('DOMContentLoaded', () => {
    const urlInput = document.getElementById('url-input');
    const scanBtn = document.getElementById('scan-btn');
    const downloadBtn = document.getElementById('download-btn');
    const scanResults = document.getElementById('scan-results');
    const scanThumb = document.getElementById('scan-thumb');
    const scanTitle = document.getElementById('scan-title');
    const scanDuration = document.getElementById('scan-duration');
    const startBtn = document.getElementById('start-btn');
    const pauseBtn = document.getElementById('pause-btn');
    const resumeBtn = document.getElementById('resume-btn');
    const queueBody = document.getElementById('queue-body');
    const queueStatus = document.getElementById('queue-status');
    const configLbl = document.getElementById('downloads-dir-lbl');
    const qualitySelect = document.getElementById('quality-select');

    let isRunning = false;
    let previousTaskStatuses = {}; // Keep track of task statuses to detect completion
    let currentScan = null;

    // Audio context for beep sound
    const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

    function playBeep() {
        if (audioCtx.state === 'suspended') {
            audioCtx.resume();
        }
        const oscillator = audioCtx.createOscillator();
        const gainNode = audioCtx.createGain();
        oscillator.connect(gainNode);
        gainNode.connect(audioCtx.destination);
        oscillator.type = 'sine';
        oscillator.frequency.setValueAtTime(880, audioCtx.currentTime); // A5 note
        gainNode.gain.setValueAtTime(0.1, audioCtx.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.00001, audioCtx.currentTime + 0.5);
        oscillator.start();
        oscillator.stop(audioCtx.currentTime + 0.5);
    }

    // Fetch initial settings
    fetch('/api/settings')
        .then(res => res.json())
        .then(data => {
            configLbl.textContent = `Downloads: ${data.downloads_dir} | Threads: ${data.concurrent_workers}`;
        });

    scanBtn.addEventListener('click', async () => {
        const text = urlInput.value.trim();
        if (!text) return;
        
        // Split by whitespace or newlines, removing empty strings
        const urls = text.split(/\s+/).filter(u => u.length > 0);
        
        if (urls.length > 1) {
            scanBtn.textContent = 'Adding...';
            scanBtn.disabled = true;
            scanResults.style.display = 'none';
            for (const url of urls) {
                try {
                    await fetch('/api/tasks', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ 
                            url: url, 
                            title: "Pending...",
                            thumbnail: "",
                            quality_id: "best",
                            quality_name: "Best Quality"
                        })
                    });
                } catch(e) {
                    console.error("Bulk add error", e);
                }
            }
            urlInput.value = '';
            scanBtn.textContent = 'Add URLs';
            scanBtn.disabled = false;
            fetchTasks();
            return;
        }

        // Single scan mode
        const url = urls[0];
        scanBtn.textContent = 'Scanning...';
        scanBtn.disabled = true;
        scanResults.style.display = 'none';
        
        try {
            const res = await fetch('/api/scan', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url })
            });
            
            if (!res.ok) {
                const errData = await res.json().catch(() => ({}));
                throw new Error(errData.detail || "Unknown Server Error");
            }
            
            const data = await res.json();
            
            currentScan = { url, ...data };
            scanThumb.src = data.thumbnail;
            scanTitle.textContent = data.title;
            scanDuration.textContent = `Duration: ${data.duration}`;
            
            // Populate qualities
            qualitySelect.innerHTML = '';
            if (data.formats && data.formats.length > 0) {
                data.formats.forEach(f => {
                    const opt = document.createElement('option');
                    opt.value = f.format_id;
                    opt.textContent = f.name;
                    qualitySelect.appendChild(opt);
                });
            } else {
                const opt = document.createElement('option');
                opt.value = 'best';
                opt.textContent = 'Best Quality';
                qualitySelect.appendChild(opt);
            }
            
            // Show result card
            scanResults.style.display = 'flex';
        } catch (e) {
            alert(`Error scanning URL:\n${e.message}`);
            console.error("Scan error details:", e);
        } finally {
            scanBtn.textContent = 'Add URLs';
            scanBtn.disabled = false;
        }
    });

    downloadBtn.addEventListener('click', async () => {
        if (!currentScan) return;
        const quality_id = qualitySelect.value;
        const quality_name = qualitySelect.options[qualitySelect.selectedIndex].text;
        
        downloadBtn.disabled = true;
        downloadBtn.textContent = 'Adding...';

        try {
            await fetch('/api/tasks', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    url: currentScan.url, 
                    title: currentScan.title,
                    thumbnail: currentScan.thumbnail,
                    quality_id,
                    quality_name
                })
            });
            urlInput.value = '';
            scanResults.style.display = 'none';
            currentScan = null;
            fetchTasks();
        } catch (e) {
            console.error("Error adding tasks", e);
        } finally {
            downloadBtn.disabled = false;
            downloadBtn.textContent = 'Download';
        }
    });

    startBtn.addEventListener('click', () => controlQueue('start'));
    pauseBtn.addEventListener('click', () => controlQueue('pause'));
    resumeBtn.addEventListener('click', () => controlQueue('resume'));

    async function controlQueue(action) {
        try {
            await fetch(`/api/${action}`, { method: 'POST' });
            if (action === 'start' || action === 'resume') {
                isRunning = true;
                startBtn.style.display = 'none';
                resumeBtn.style.display = 'none';
                pauseBtn.style.display = 'inline-block';
                queueStatus.textContent = 'Running';
                queueStatus.style.color = '#10b981';
            } else if (action === 'pause') {
                isRunning = false;
                pauseBtn.style.display = 'none';
                resumeBtn.style.display = 'inline-block';
                queueStatus.textContent = 'Paused';
                queueStatus.style.color = '#f59e0b';
            }
            fetchTasks();
        } catch (e) {
            console.error(`Error with ${action} action`, e);
        }
    }

    async function removeTask(id) {
        try {
            await fetch(`/api/tasks/${id}`, { method: 'DELETE' });
            fetchTasks();
        } catch (e) {
            console.error("Error removing task", e);
        }
    }

    async function controlTask(id, action) {
        try {
            await fetch(`/api/tasks/${id}/${action}`, { method: 'POST' });
            fetchTasks();
        } catch(e) {
            console.error(`Error with task ${action}`, e);
        }
    }

    async function fetchTasks() {
        try {
            const res = await fetch('/api/tasks');
            const tasks = await res.json();
            
            // Check for completed tasks to play beep
            tasks.forEach(task => {
                if (task.status === 'completed' && previousTaskStatuses[task.id] && previousTaskStatuses[task.id] !== 'completed') {
                    playBeep();
                }
                previousTaskStatuses[task.id] = task.status;
            });
            
            renderTasks(tasks);
            
            // Check if queue has any active downloading tasks
            const hasActive = tasks.some(t => t.status === 'downloading');
            if (!hasActive && isRunning) {
                // If we thought it was running but no tasks are downloading and all are done/pending
                // Let's not touch the UI buttons aggressively, let user control it
            }
        } catch (e) {
            console.error("Error fetching tasks", e);
        }
    }

    function renderTasks(tasks) {
        queueBody.innerHTML = '';
        tasks.forEach(task => {
            const tr = document.createElement('tr');
            
            // Determine if remove button should be disabled
            const canRemove = task.status === 'pending' || task.status === 'paused' || task.status === 'failed' || task.status === 'completed';
            const isDownloading = task.status === 'downloading';
            const isPaused = task.status === 'paused';
            
            tr.innerHTML = `
                <td>
                    <div class="info-cell">
                        ${task.thumbnail ? `<img src="${task.thumbnail}" alt="thumb">` : ''}
                        <div class="info-text">
                            <span class="info-title" title="${task.title}">${task.title}</span>
                            <span class="info-url" title="${task.url}">${task.url}</span>
                        </div>
                    </div>
                </td>
                <td>${task.quality_name}</td>
                <td><span class="status-badge status-${task.status}">${task.status}</span></td>
                <td>
                    ${task.progress.toFixed(1)}%
                    <div class="progress-container">
                        <div class="progress-bar" style="width: ${task.progress}%"></div>
                    </div>
                </td>
                <td>${task.speed}</td>
                <td>${task.eta}</td>
                <td>
                    <div class="action-buttons">
                        ${isDownloading ? `<button class="warning" onclick="window.controlTaskHandler('${task.id}', 'pause')">Pause</button>` : ''}
                        ${isPaused ? `<button class="success" onclick="window.controlTaskHandler('${task.id}', 'resume')">Resume</button>` : ''}
                        <button class="danger" onclick="window.removeTaskHandler('${task.id}')" ${!canRemove ? 'disabled' : ''}>
                            Remove
                        </button>
                    </div>
                </td>
            `;
            queueBody.appendChild(tr);
        });
    }

    // Expose for inline onclick
    window.removeTaskHandler = removeTask;
    window.controlTaskHandler = controlTask;

    // Poll every second
    setInterval(fetchTasks, 1000);
    fetchTasks();
});
