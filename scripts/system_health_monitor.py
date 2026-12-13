#!/usr/bin/env python3
"""
System Health Monitoring Script
Monitors CPU, memory, disk usage, and running process count against thresholds.
Logs alerts to console and system_health.log.
"""

import logging
import os
import shutil
import time

CPU_THRESHOLD = 80.0
MEMORY_THRESHOLD = 80.0
DISK_THRESHOLD = 80.0
PROCESS_THRESHOLD = 300
LOG_FILE = "system_health.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(),
    ],
)


def get_cpu_usage() -> float:
    """Calculate CPU usage percentage from /proc/stat over a 1-second interval."""
    def read_cpu():
        with open("/proc/stat", "r", encoding="utf-8") as f:
            parts = [float(x) for x in f.readline().split()[1:8]]
        idle = parts[3] + parts[4]
        total = sum(parts)
        return idle, total

    idle1, total1 = read_cpu()
    time.sleep(1)
    idle2, total2 = read_cpu()
    diff_total = total2 - total1
    if diff_total == 0:
        return 0.0
    return round((1.0 - (idle2 - idle1) / diff_total) * 100, 2)


def get_memory_usage() -> float:
    """Calculate RAM usage percentage from /proc/meminfo."""
    meminfo = {}
    with open("/proc/meminfo", "r", encoding="utf-8") as f:
        for line in f:
            key, val = line.split(":", 1)
            meminfo[key.strip()] = int(val.strip().split()[0])
    total = meminfo.get("MemTotal", 1)
    available = meminfo.get("MemAvailable", 0)
    return round(((total - available) / total) * 100, 2)


def get_disk_usage(path: str = "/") -> float:
    """Calculate root filesystem usage percentage."""
    usage = shutil.disk_usage(path)
    return round((usage.used / usage.total) * 100, 2)


def get_process_count() -> int:
    """Return total number of active processes."""
    return len([pid for pid in os.listdir("/proc") if pid.isdigit()])


def check_health() -> None:
    cpu = get_cpu_usage()
    mem = get_memory_usage()
    disk = get_disk_usage("/")
    procs = get_process_count()

    logging.info(
        f"Metrics -> CPU: {cpu}% | Memory: {mem}% | Disk: {disk}% | Processes: {procs}"
    )

    if cpu > CPU_THRESHOLD:
        logging.warning(f"ALERT: CPU usage ({cpu}%) exceeded {CPU_THRESHOLD}%!")
    if mem > MEMORY_THRESHOLD:
        logging.warning(f"ALERT: Memory usage ({mem}%) exceeded {MEMORY_THRESHOLD}%!")
    if disk > DISK_THRESHOLD:
        logging.warning(f"ALERT: Disk usage ({disk}%) exceeded {DISK_THRESHOLD}%!")
    if procs > PROCESS_THRESHOLD:
        logging.warning(
            f"ALERT: Running processes ({procs}) exceeded {PROCESS_THRESHOLD}!"
        )


if __name__ == "__main__":
    check_health()
