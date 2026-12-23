#!/usr/bin/env python
"""
System Health CLI: Reports system health (CPU, RAM, disk, and top processes)
"""

import argparse
import logging
import sys
from datetime import datetime

import psutil
from rich.console import Console
from rich.logging import RichHandler
from rich.table import Table

console = Console()

logging.basicConfig(
    level=logging.DEBUG,
    format="%(message)s",
    datefmt="%H:%M:%S",
    handlers=[RichHandler(rich_tracebacks=True)]
)

def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="System Health CLI")
    parser.add_argument("--linux","-l", action="store_true",
                        help="Optional flag to give additional info on a linux machine")
    return parser.parse_args()

def get_system_info(linux: bool = False):
    table = Table(title="System Information", header_style="bold cyan")
    table.add_column("Category", style="bold magenta", width=18)
    table.add_column("Metric", style="white", width=24)
    table.add_column("Value", style="green")

    # CPU Info
    table.add_row("CPU", "Physical Cores", str(psutil.cpu_count(logical=False)))
    table.add_row("CPU", "Logical Cores", str(psutil.cpu_count(logical=True)))
    table.add_row("CPU", "Current Usage (1s)", f"{psutil.cpu_percent(interval=1)}%")
    if linux:
        try:
            l1, l5, l15 = psutil.getloadavg()
            table.add_row(
                "CPU", "Load Average (1/5/15m)", f"{l1:.2f}, {l5:.2f}, {l15:.2f}"
            )
        except (AttributeError, OSError):
            table.add_row("CPU", "Load Average", "N/A")

    # Memory Info
    mem = psutil.virtual_memory()
    table.add_section()
    table.add_row("Memory", "Total RAM", f"{mem.total / (1024 ** 3):.2f} GB")
    table.add_row("Memory", "Available RAM", f"{mem.available / (1024 ** 3):.2f} GB")
    used_ram_gb = mem.used / (1024 ** 3)
    table.add_row("Memory", "Used RAM", f"{used_ram_gb:.2f} GB ({mem.percent}%)")

    # Network Info
    net = psutil.net_io_counters()
    table.add_section()
    table.add_row("Network", "Sent", f"{net.bytes_sent / (1024 ** 3):.2f} GB")
    table.add_row("Network", "Received", f"{net.bytes_recv / (1024 ** 3):.2f} GB")

    # System Info
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    table.add_section()
    table.add_row("System", "Boot Time", boot_time.strftime("%Y-%m-%d %H:%M:%S"))

    console.print(table)

def check_system_health() -> bool:
    healthy = True

    # 1. Memory Health Check
    mem = psutil.virtual_memory().percent
    if mem >= 95.0:
        logging.error(f"Memory usage is critically high ({mem}%). Free up memory.")
        healthy = False
    elif mem >= 80.0:
        logging.warning(f"Memory usage is moderately high ({mem}%).")
        healthy = False
    else:
        logging.info(f"Memory usage is within acceptable limits ({mem}%).")

    # 2. CPU Usage Check
    cpu = psutil.cpu_percent(interval=1)
    if cpu >= 90.0:
        logging.error(f"CPU usage is critically high ({cpu}%).")
        healthy = False
    elif cpu >= 75.0:
        logging.warning(f"CPU usage is elevated ({cpu}%).")
        healthy = False
    else:
        logging.info(f"CPU usage is within acceptable limits ({cpu}%).")

    # 3. Disk Usage Check
    try:
        disk = psutil.disk_usage('/')
        free_gb = disk.free / (1024 ** 3)
        if disk.percent >= 90.0:
            logging.error(
                f"Disk usage is critically high ({disk.percent}%)."
                f" Free: {free_gb:.2f} GB."
            )
            healthy = False
        elif disk.percent >= 80.0:
            logging.warning(
                f"Disk usage is moderately high ({disk.percent}%)."
                f" Free: {free_gb:.2f} GB."
            )
            healthy = False
        else:
            logging.info(f"Disk usage is within acceptable limits ({disk.percent}%).")
    except Exception as e:
        logging.debug(f"Could not check disk usage: {e}")

    # 4. Swap Memory Check
    swap = psutil.swap_memory()
    if swap.total > 0:
        if swap.percent >= 80.0:
            logging.warning(f"Swap memory usage is high ({swap.percent}%).")
            healthy = False
        else:
            logging.info(
                f"Swap memory usage is within acceptable limits ({swap.percent}%)."
            )

    return healthy

def main():
    args = parse_arguments()
    get_system_info(linux=args.linux)
    is_healthy = check_system_health()
    if is_healthy:
        logging.info("Overall System Status: HEALTHY")
        return 0
    else:
        logging.warning("Overall System Status: UNHEALTHY / ATTENTION REQUIRED")
        return 1


if __name__ == "__main__":
    sys.exit(main())

