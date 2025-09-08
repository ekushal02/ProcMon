# ProcMon - Python Process Monitor & Reclaimer

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)]()
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

ProcMon is a **Python-based process monitoring, alerting, and auto-reclamation tool**.  
It tracks high CPU or memory processes, sends alerts, and optionally terminates problematic processes.

---

## 🚀 Features

### Monitor
- Continuously checks processes against CPU/memory thresholds.
- Logs high-resource usage and prints alerts to console.
- Supports Slack, Email, and desktop notifications.

### Reclaimer
- Automatically terminates high-resource processes.
- Dry-run mode for safe testing.
- Respects whitelisted and essential system processes.

### Interactive CLI Dashboard
- Live table of top processes with CPU, memory, user, and status.
- Highlights processes exceeding thresholds in **red**.
- Auto-refresh with configurable interval.

### Simulation Utility
- Spawn memory or CPU load to test monitor and reclaimer.

---

## 🛠️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/ekushal02/ProcMon.git
cd procmon
```
### 2. Create a virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

## 🏃‍♂️ Usage

All commands are executed via main.py.

### 1️⃣ Monitor
```bash
python main.py --config config.yaml monitor
```

- Starts continuous monitoring.
- Alerts printed to console and logged.
- Supports Slack, Email, and desktop notifications.

### 2️⃣ Reclaimer
```bash
python main.py --config config.yaml reclaim
```

- Continuously scans and reclaims processes above thresholds.

#### Dry-run for safe testing:
```bash
python main.py --config config.yaml reclaim --once --dry-run
```

#### Options:

- --once → single scan and exit

- --dry-run → do not actually terminate processes

### 3️⃣ Interactive Dashboard
```bash
python main.py --config config.yaml interactive
```

- Shows live table of top processes.
- Highlights CPU/memory threshold breaches in red.
- Refreshes automatically based on poll_interval_seconds.

### 4️⃣ Simulation
```bash
python main.py simulate --mem 300 --cpu-workers 2 --duration 60
```

#### Arguments:

- --mem → MB of memory to allocate
- --cpu-workers → number of CPU-intensive threads
- --duration → duration in seconds