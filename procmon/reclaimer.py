import time
import psutil
import logging
from .utils import safe_proc_info, is_essential_process

logger = logging.getLogger(__name__)

class Reclaimer:
    """Terminate heavy processes based on thresholds."""

    def __init__(self, cfg, notifier):
        self.cfg = cfg
        self.notifier = notifier
        self.interval = cfg.get("poll_interval_seconds", 5)
        self.cpu_threshold = cfg.get("cpu_threshold_percent", 50.0)
        self.mem_threshold = cfg.get("mem_threshold_percent", 20.0)
        self.grace = cfg.get("grace_period_seconds", 5)
        self.restrict_user = cfg.get("restrict_to_current_user", True)
        self.allow_system = cfg.get("allow_system", False)

    def candidates(self):
        """Return processes eligible for remediation."""
        cands = []
        for p in psutil.process_iter(attrs=[]):
            info = safe_proc_info(p)
            if info is None:
                continue
            if self.restrict_user:
                try:
                    if info["username"] != psutil.Process().username():
                        continue
                except Exception:
                    pass
            if is_essential_process(info, self.cfg) and not self.allow_system:
                continue
            if info["cpu_percent"] >= self.cpu_threshold or info["memory_percent"] >= self.mem_threshold:
                cands.append(info)
        return cands

    def remediate(self, proc_info, dry_run=True):
        """Terminate a single process, respecting dry-run flag."""
        pid = proc_info["pid"]
        name = proc_info["name"]
        title = f"Reclaimer action for {name} (pid={pid})"
        body = f"Attempting SIGTERM -> SIGKILL if needed. CPU={proc_info['cpu_percent']:.1f} MEM={proc_info['memory_percent']:.1f}"
        self.notifier.notify(title, body)
        if dry_run:
            logger.info("Dry-run: would terminate pid %s (%s)", pid, name)
            return False
        try:
            p = psutil.Process(pid)
            p.terminate()
            try:
                p.wait(timeout=self.grace)
                logger.info("Process %s (pid=%s) terminated", name, pid)
                return True
            except psutil.TimeoutExpired:
                logger.warning("SIGTERM timed out; sending SIGKILL to pid %s", pid)
                p.kill()
                p.wait(timeout=5)
                logger.info("Process %s (pid=%s) killed", name, pid)
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            logger.exception("Failed to remediate pid %s: %s", pid, e)
            return False

    def run_once(self, dry_run=True):
        """Run a single scan and remediation."""
        cands = self.candidates()
        logger.info("Found %d candidates", len(cands))
        acted = 0
        for pr in cands:
            if self.remediate(pr, dry_run=dry_run):
                acted += 1
        logger.info("Remediation finished. acted=%d", acted)
        return acted

    def run_forever(self, dry_run=True):
        """Continuously scan and remediate heavy processes."""
        logger.info("Starting Reclaimer (interval=%ss) dry_run=%s", self.interval, dry_run)
        # Initialize CPU counters
        for p in psutil.process_iter():
            try:
                p.cpu_percent(interval=None)
            except Exception:
                pass
        while True:
            time.sleep(self.interval)
            self.run_once(dry_run=dry_run)
