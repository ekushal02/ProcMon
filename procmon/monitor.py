import time
import psutil
import logging
from .utils import safe_proc_info, is_essential_process

logger = logging.getLogger(__name__)

class ProcessMonitor:
    """Monitor processes and send alerts for high resource usage."""

    def __init__(self, cfg, notifier):
        self.cfg = cfg
        self.notifier = notifier
        self.interval = cfg.get("poll_interval_seconds", 5)
        self.cpu_threshold = cfg.get("cpu_threshold_percent", 50.0)
        self.mem_threshold = cfg.get("mem_threshold_percent", 20.0)
        self.restrict_user = cfg.get("restrict_to_current_user", True)

    def _initialize_counters(self):
        """Initialize CPU percent counters for all processes."""
        for p in psutil.process_iter(attrs=[]):
            try:
                p.cpu_percent(interval=None)
            except Exception:
                pass

    def sample(self):
        """Return list of process info snapshots."""
        results = []
        for p in psutil.process_iter(attrs=[]):
            info = safe_proc_info(p)
            if info:
                results.append(info)
        return results

    def run_forever(self):
        """Start monitoring loop indefinitely."""
        logger.info("Starting ProcessMonitor (interval=%ss)", self.interval)
        self._initialize_counters()
        while True:
            time.sleep(self.interval)
            procs = self.sample()
            for info in procs:
                if self.restrict_user:
                    try:
                        if info["username"] != psutil.Process().username():
                            continue
                    except Exception:
                        pass
                if info["cpu_percent"] >= self.cpu_threshold or info["memory_percent"] >= self.mem_threshold:
                    if is_essential_process(info, self.cfg):
                        logger.debug("Essential process skipped: %s", info)
                        continue
                    title = f"High resource usage: {info['name']} (pid={info['pid']})"
                    body = f"CPU={info['cpu_percent']:.1f}% MEM={info['memory_percent']:.1f}% user={info['username']}"
                    self.notifier.notify(title, body)
