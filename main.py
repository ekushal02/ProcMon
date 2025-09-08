#!/usr/bin/env python3
"""
procmon CLI: Monitor, Reclaim, Simulate, Interactive Dashboard
"""

import argparse
import yaml
import logging
import os
from pathlib import Path

from procmon.monitor import ProcessMonitor
from procmon.reclaimer import Reclaimer
from procmon.notifier import Notifier
from simulate import mem_cpu_eater
from procmon.interactive import InteractiveDashboard

DEFAULT_CONFIG = "config.yaml"

# --------------------- Utility Functions ---------------------

def load_config(path):
    """Load YAML configuration."""
    with open(path, "r") as f:
        return yaml.safe_load(f)

def setup_logging(log_file, level):
    """Configure logging to file and console."""
    Path(os.path.dirname(log_file) or ".").mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=log_file,
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(message)s"
    )
    console = logging.StreamHandler()
    console.setLevel(getattr(logging, level.upper(), logging.INFO))
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    console.setFormatter(formatter)
    logging.getLogger().addHandler(console)

# --------------------- Command Handlers ---------------------

def cmd_monitor(args):
    """Run resource monitor: alerts only."""
    cfg = load_config(args.config)
    setup_logging(cfg.get("log_file", "procmon.log"), cfg.get("log_level", "INFO"))
    notifier = Notifier(cfg)
    monitor = ProcessMonitor(cfg, notifier)
    monitor.run_forever()

def cmd_reclaim(args):
    """Run reclaimer: auto remediate heavy processes."""
    cfg = load_config(args.config)
    setup_logging(cfg.get("log_file", "procmon.log"), cfg.get("log_level", "INFO"))
    notifier = Notifier(cfg)
    reclaimer = Reclaimer(cfg, notifier)
    if args.once:
        reclaimer.run_once(dry_run=args.dry_run)
    else:
        reclaimer.run_forever(dry_run=args.dry_run)

def cmd_simulate(args):
    """Spawn memory/CPU load for demo/testing."""
    mem_cpu_eater(mem_mb=args.mem, cpu_workers=args.cpu_workers, duration=args.duration)

def cmd_interactive(args):
    """Run interactive CLI dashboard."""
    cfg = load_config(args.config)
    setup_logging(cfg.get("log_file", "procmon.log"), cfg.get("log_level", "INFO"))
    notifier = Notifier(cfg)
    dashboard = InteractiveDashboard(cfg, notifier)
    dashboard.run()

# --------------------- Main CLI ---------------------

def main():
    parser = argparse.ArgumentParser(prog="procmon")
    parser.add_argument("--config", "-c", default=DEFAULT_CONFIG)
    sub = parser.add_subparsers(dest="cmd")

    # Monitor
    p_mon = sub.add_parser("monitor", help="Run the monitor (alerts only).")
    p_mon.set_defaults(func=cmd_monitor)

    # Reclaim
    p_rec = sub.add_parser("reclaim", help="Run the reclaimer (auto remediate).")
    p_rec.add_argument("--once", action="store_true", help="Run a single scan and exit")
    p_rec.add_argument("--dry-run", action="store_true", help="Don't actually kill anything")
    p_rec.set_defaults(func=cmd_reclaim)

    # Simulate
    p_sim = sub.add_parser("simulate", help="Spawn memory/CPU load for demo.")
    p_sim.add_argument("--mem", type=int, default=200, help="MB per worker to allocate")
    p_sim.add_argument("--cpu-workers", type=int, default=0, help="CPU busy workers")
    p_sim.add_argument("--duration", type=int, default=60, help="Duration seconds")
    p_sim.set_defaults(func=cmd_simulate)

    # Interactive Dashboard
    p_int = sub.add_parser("interactive", help="Run interactive CLI dashboard.")
    p_int.set_defaults(func=cmd_interactive)

    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        return
    args.func(args)

if __name__ == "__main__":
    main()
