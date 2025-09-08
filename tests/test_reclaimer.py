import pytest
from types import SimpleNamespace
from procmon.reclaimer import Reclaimer
from procmon.notifier import Notifier

class DummyNotifier:
    def __init__(self):
        self.events = []
    def notify(self, title, body):
        self.events.append((title, body))

def make_proc(pid, name, username, cpu, mem):
    return {"pid": pid, "name": name, "username": username, "cpu_percent": cpu, "memory_percent": mem, "status": "running"}

def test_candidate_selection(monkeypatch):
    cfg = {
        "poll_interval_seconds": 1,
        "cpu_threshold_percent": 10.0,
        "mem_threshold_percent": 5.0,
        "restrict_to_current_user": True,
        "whitelist_process_names": ["keepme"],
    }
    notifier = DummyNotifier()
    re = Reclaimer(cfg, notifier)

    fake_procs = [
        SimpleNamespace(
            pid=101,
            name=lambda: "a",
            username=lambda: "you",
            cpu_percent=lambda interval=None: 20.0,
            memory_percent=lambda: 1.0,
            status=lambda: "running",
            create_time=lambda: 0.0
        ),
        SimpleNamespace(
            pid=102,
            name=lambda: "b",
            username=lambda: "other",
            cpu_percent=lambda interval=None: 50.0,
            memory_percent=lambda: 0.5,
            status=lambda: "running",
            create_time=lambda: 0.0
        ),
        SimpleNamespace(
            pid=103,
            name=lambda: "keepme",
            username=lambda: "you",
            cpu_percent=lambda interval=None: 80.0,
            memory_percent=lambda: 80.0,
            status=lambda: "running",
            create_time=lambda: 0.0
        ),
    ]

    monkeypatch.setattr("psutil.process_iter", lambda attrs=None: fake_procs)
    monkeypatch.setattr("psutil.Process", lambda pid=None: SimpleNamespace(username=lambda: "you"))
    cands = re.candidates()
    assert any(c["pid"] == 101 for c in cands)
    assert not any(c["pid"] == 102 for c in cands)
    assert not any(c["pid"] == 103 for c in cands)
