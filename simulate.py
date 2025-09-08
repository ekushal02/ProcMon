"""
Utility to spawn CPU / memory load for demoing procmon.
"""
import argparse
import time
import multiprocessing
import threading

def mem_worker(mb, duration):
    arr = []
    try:
        block = bytearray(1024 * 1024)  # 1MB block
        for _ in range(mb):
            arr.append(block[:])
        time.sleep(duration)
    except Exception:
        time.sleep(duration)

def busy_cpu(duration):
    end = time.time() + duration
    while time.time() < end:
        x = 0
        for i in range(1000):
            x += i*i

def mem_cpu_eater(mem_mb=200, cpu_workers=0, duration=60):
    workers = []
    for _ in range(max(1, cpu_workers)):
        t = threading.Thread(target=busy_cpu, args=(duration,), daemon=True)
        t.start()
        workers.append(t)
    p = multiprocessing.Process(target=mem_worker, args=(mem_mb, duration))
    p.start()
    p.join()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mem", type=int, default=200)
    parser.add_argument("--cpu-workers", type=int, default=0)
    parser.add_argument("--duration", type=int, default=60)
    args = parser.parse_args()
    mem_cpu_eater(args.mem, args.cpu_workers, args.duration)
