import psutil
import os
import logging

logger = logging.getLogger(__name__)

def current_user():
    """Return current system user."""
    try:
        return os.getlogin()
    except Exception:
        return psutil.Process().username()

def safe_proc_info(proc):
    """
    Return a dictionary of process info.
    Handles dead processes and access errors safely.
    """
    try:
        return {
            "pid": proc.pid,
            "name": proc.name(),
            "username": proc.username(),
            "cpu_percent": proc.cpu_percent(interval=None),
            "memory_percent": proc.memory_percent(),
            "status": proc.status(),
            "create_time": proc.create_time()
        }
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return None

def is_essential_process(proc_info, cfg):
    """
    Determine if process is essential and should be skipped.
    - PID 1 (system init)
    - Whitelisted names in config
    """
    if proc_info is None:
        return True
    pid = proc_info["pid"]
    name = proc_info["name"]
    whitelist = cfg.get("whitelist_process_names", [])
    if pid == 1 or name in whitelist:
        return True
    return False

def log_and_print(msg, level="info"):
    """Log and print simultaneously."""
    f = getattr(logging, level, logging.info)
    f(msg)
    print(msg)
