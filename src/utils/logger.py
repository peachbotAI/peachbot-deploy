import os
from datetime import datetime

LOG_DIR = "logs"
RUNTIME_LOG = os.path.join(LOG_DIR, "runtime.log")
EVENT_LOG = os.path.join(LOG_DIR, "events.log")


def _ensure_logs():
    os.makedirs(LOG_DIR, exist_ok=True)


def _write(file, message):
    _ensure_logs()
    with open(file, "a", encoding="utf-8") as f:
        f.write(message + "\n")


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ---------- PUBLIC API ----------

def log_cycle(node: str, value: float, decision: str, status: str):
    msg = f"[{timestamp()}] NODE={node} VALUE={value:.3f} DECISION={decision} STATUS={status}"
    _write(RUNTIME_LOG, msg)


def log_anomaly(node: str, value: float):
    msg = f"[{timestamp()}] ANOMALY NODE={node} VALUE={value:.3f}"
    _write(EVENT_LOG, msg)


def log_event(message: str):
    msg = f"[{timestamp()}] {message}"
    _write(EVENT_LOG, msg)