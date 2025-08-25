import psutil
import time
import logging

def log_system_stats():
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory().percent
    logging.info("CPU: %s%% | Memory: %s%%", cpu, mem)

def monitor_loop(interval_seconds=5, cpu_threshold=90, mem_threshold=85, iterations=None):
    count = 0
    while iterations is None or count < iterations:
        log_system_stats()
        time.sleep(interval_seconds)
        count += 1
