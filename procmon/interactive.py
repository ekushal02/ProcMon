"""
Interactive CLI dashboard using Rich.
Shows live process table and highlights high CPU/memory usage.
"""
import time
import psutil
from rich.live import Live
from rich.table import Table
from rich.console import Console
from procmon.utils import safe_proc_info
from procmon.reclaimer import Reclaimer

console = Console()

class InteractiveDashboard:
    """Real-time CLI dashboard for top processes."""

    def __init__(self, cfg, notifier):
        self.cfg = cfg
        self.notifier = notifier
        self.reclaimer = Reclaimer(cfg, notifier)
        self.refresh_interval = cfg.get("poll_interval_seconds", 2)

    def get_top_processes(self, limit=10):
        """Return top N processes sorted by CPU usage."""
        procs = []
        for p in psutil.process_iter(attrs=[]):
            info = safe_proc_info(p)
            if info:
                procs.append(info)
        procs.sort(key=lambda x: x["cpu_percent"], reverse=True)
        return procs[:limit]

    def render_table(self):
        """Render process table with color highlights."""
        table = Table(title="Top Processes")
        table.add_column("PID", justify="right")
        table.add_column("Name")
        table.add_column("CPU %", justify="right")
        table.add_column("MEM %", justify="right")
        table.add_column("User")
        table.add_column("Status")
        for p in self.get_top_processes():
            cpu_color = "red" if p["cpu_percent"] >= self.cfg.get("cpu_threshold_percent", 50) else "green"
            mem_color = "red" if p["memory_percent"] >= self.cfg.get("mem_threshold_percent", 20) else "green"
            table.add_row(
                str(p["pid"]),
                p["name"],
                f"[{cpu_color}]{p['cpu_percent']:.1f}[/{cpu_color}]",
                f"[{mem_color}]{p['memory_percent']:.1f}[/{mem_color}]",
                p["username"],
                p["status"]
            )
        return table

    def run(self):
        """Run the live dashboard."""
        with Live(console=console, refresh_per_second=1) as live:
            while True:
                table = self.render_table()
                live.update(table)
                time.sleep(self.refresh_interval)
